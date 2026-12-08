import json
from decimal import Decimal
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.http import JsonResponse, HttpResponse
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator
from django.core.mail import send_mail
from django.conf import settings
from django.db.models import Q, Count

from .models import Car, Make, TestDriveBooking, Enquiry
from .forms import EnquiryForm, TestDriveBookingForm, CarForm
from .captcha_utils import set_session_captcha, generate_captcha


def home_view(request):
    """
    Landing page:
    - Premium showcase of featured vehicles
    - Latest additions
    - Brand makes with inventory counts
    - Quick search widget
    - Dealership trust pillars & customer reviews
    """
    makes = Make.objects.annotate(
        car_count=Count('cars')
    ).order_by('name')

    featured_cars = Car.objects.filter(is_featured=True, is_sold=False).select_related('make')[:4]
    latest_cars = Car.objects.filter(is_sold=False).select_related('make')[:6]

    total_in_stock = Car.objects.filter(is_sold=False).count()
    total_sold = Car.objects.filter(is_sold=True).count()

    context = {
        'makes': makes,
        'featured_cars': featured_cars,
        'latest_cars': latest_cars,
        'body_types': Car.BODY_TYPES,
        'total_in_stock': total_in_stock,
        'total_sold': total_sold,
    }
    return render(request, 'dealership/home.html', context)


def car_list_view(request):
    """
    Inventory browsing page supporting combined multi-filtering and sorting:
    - Filter by Make
    - Filter by Price range (min_price, max_price)
    - Filter by Body Type, Transmission, Fuel Type
    - Availability filter (All, In Stock, Sold)
    - Text search (make name, model, description, color)
    - Sort results by Price (low-to-high, high-to-low), Newest, Mileage
    """
    queryset = Car.objects.select_related('make').all()

    # Query parameters
    make_slug = request.GET.get('make', '').strip()
    min_price = request.GET.get('min_price', '').strip()
    max_price = request.GET.get('max_price', '').strip()
    body_type = request.GET.get('body_type', '').strip()
    transmission = request.GET.get('transmission', '').strip()
    fuel_type = request.GET.get('fuel_type', '').strip()
    availability = request.GET.get('availability', 'available').strip()
    search_query = request.GET.get('q', '').strip()
    sort_by = request.GET.get('sort', 'newest').strip()

    # Filter: Search query
    if search_query:
        queryset = queryset.filter(
            Q(model__icontains=search_query) |
            Q(make__name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(exterior_color__icontains=search_query) |
            Q(key_features__icontains=search_query)
        )

    # Filter: Make
    if make_slug:
        queryset = queryset.filter(make__slug=make_slug)

    # Filter: Min Price
    if min_price:
        try:
            queryset = queryset.filter(price__gte=Decimal(min_price))
        except (ValueError, TypeError):
            pass

    # Filter: Max Price
    if max_price:
        try:
            queryset = queryset.filter(price__lte=Decimal(max_price))
        except (ValueError, TypeError):
            pass

    # Filter: Body Type
    if body_type:
        queryset = queryset.filter(body_type=body_type)

    # Filter: Transmission
    if transmission:
        queryset = queryset.filter(transmission=transmission)

    # Filter: Fuel Type
    if fuel_type:
        queryset = queryset.filter(fuel_type=fuel_type)

    # Filter: Availability
    if availability == 'available':
        queryset = queryset.filter(is_sold=False)
    elif availability == 'sold':
        queryset = queryset.filter(is_sold=True)
    # 'all' includes both

    # Sorting
    if sort_by == 'price_asc':
        queryset = queryset.order_by('price')
    elif sort_by == 'price_desc':
        queryset = queryset.order_by('-price')
    elif sort_by == 'mileage_asc':
        queryset = queryset.order_by('mileage')
    elif sort_by == 'year_desc':
        queryset = queryset.order_by('-year', '-created_at')
    else:  # 'newest' default
        queryset = queryset.order_by('-created_at')

    # Pagination: 6 cars per page for a comfortable responsive grid
    paginator = Paginator(queryset, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    makes = Make.objects.annotate(car_count=Count('cars')).order_by('name')

    # Preserve GET parameters across pagination links (excluding 'page')
    get_params = request.GET.copy()
    if 'page' in get_params:
        del get_params['page']
    query_string = get_params.urlencode()

    context = {
        'page_obj': page_obj,
        'cars': page_obj.object_list,
        'total_results': paginator.count,
        'makes': makes,
        'body_types': Car.BODY_TYPES,
        'transmissions': Car.TRANSMISSIONS,
        'fuel_types': Car.FUEL_TYPES,
        'selected_make': make_slug,
        'selected_min_price': min_price,
        'selected_max_price': max_price,
        'selected_body_type': body_type,
        'selected_transmission': transmission,
        'selected_fuel_type': fuel_type,
        'selected_availability': availability,
        'selected_sort': sort_by,
        'search_query': search_query,
        'query_string': query_string,
    }
    return render(request, 'dealership/car_list.html', context)


def car_detail_view(request, pk):
    """
    Detailed vehicle review page:
    - High-resolution gallery
    - Full engineering specifications
    - Finance calculation preview
    - Action buttons: Book Test Drive / Enquiry
    - Similar vehicle recommendations
    """
    car = get_object_or_404(Car.objects.select_related('make'), pk=pk)

    # Similar recommendations (same body type or same make, excluding current car)
    similar_cars = Car.objects.filter(
        Q(make=car.make) | Q(body_type=car.body_type),
        is_sold=False
    ).exclude(pk=car.pk).select_related('make')[:3]

    context = {
        'car': car,
        'features': car.get_features_list(),
        'similar_cars': similar_cars,
    }
    return render(request, 'dealership/car_detail.html', context)


def test_drive_view(request):
    """
    Booking a test drive for a specific car on a specific day:
    - Allows pre-selection via ?car_id=<id>
    - Ensures date validation (cannot book past dates)
    - Generates unique reference code
    - Sends email notification to dealership sales desk & customer
    """
    initial_data = {}
    car_id = request.GET.get('car_id')
    selected_car = None

    if car_id:
        try:
            selected_car = Car.objects.get(pk=car_id, is_sold=False)
            initial_data['car'] = selected_car
        except Car.DoesNotExist:
            pass

    if request.method == 'POST':
        form = TestDriveBookingForm(request.POST)
        if form.is_valid():
            booking = form.save()

            # Email notification
            email_subject = f"Test Drive Booking Confirmed: {booking.reference_number}"
            email_message = (
                f"Dear {booking.full_name},\n\n"
                f"Thank you for booking a test drive with Gihan Motors.\n\n"
                f"Booking Reference: {booking.reference_number}\n"
                f"Vehicle: {booking.car.year} {booking.car.make.name} {booking.car.model}\n"
                f"Appointment Date: {booking.booking_date}\n"
                f"Appointment Time: {booking.time_slot}\n"
                f"Showroom Location: No: 215 E, Kandalanda, Homagama\n\n"
                f"Please ensure you bring your full valid driver's licence.\n"
                f"Our VIP Concierge Specialist will meet you on arrival.\n\n"
                f"Warm regards,\n"
                f"Gihan Motors Client Relations"
            )

            try:
                send_mail(
                    subject=email_subject,
                    message=email_message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[booking.email, settings.DEALERSHIP_CONTACT_EMAIL],
                    fail_silently=True,
                )
            except Exception:
                pass

            messages.success(
                request,
                f"Your test drive appointment has been booked! Reference code: {booking.reference_number}"
            )
            return redirect('dealership:test_drive_success', ref=booking.reference_number)
        else:
            messages.error(request, "Please correct the errors in the booking form.")
    else:
        form = TestDriveBookingForm(initial=initial_data)

    context = {
        'form': form,
        'selected_car': selected_car,
    }
    return render(request, 'dealership/test_drive_booking.html', context)


def test_drive_success_view(request, ref):
    """Shows booking confirmation card and reference."""
    booking = get_object_or_404(TestDriveBooking.objects.select_related('car', 'car__make'), reference_number=ref)
    return render(request, 'dealership/test_drive_success.html', {'booking': booking})


def enquiry_view(request):
    """
    Enquiries page which can be used to email the company, with a “CAPTCHA” present.
    - Pre-populates car if requested via ?car_id=<id>
    - Dynamic session-based visual arithmetic CAPTCHA
    - Server-side verification
    - Dispatches email to dealership sales desk & customer
    """
    initial_data = {}
    car_id = request.GET.get('car_id')
    selected_car = None

    if car_id:
        try:
            selected_car = Car.objects.get(pk=car_id)
            initial_data['car'] = selected_car
            initial_data['subject'] = f"Enquiry: {selected_car.year} {selected_car.make.name} {selected_car.model}"
            initial_data['enquiry_type'] = 'Vehicle Info'
        except Car.DoesNotExist:
            pass

    if request.method == 'POST':
        form = EnquiryForm(request.POST, request=request)
        if form.is_valid():
            enquiry = form.save()

            # Email the dealership and customer
            email_subject = f"Gihan Motors Enquiry #{enquiry.pk}: {enquiry.subject}"
            email_message = (
                f"New customer enquiry received:\n\n"
                f"Customer Name: {enquiry.name}\n"
                f"Customer Email: {enquiry.email}\n"
                f"Customer Phone: {enquiry.phone}\n"
                f"Category: {enquiry.get_enquiry_type_display()}\n"
                f"Vehicle Referenced: {enquiry.car if enquiry.car else 'None'}\n"
                f"Subject: {enquiry.subject}\n\n"
                f"Message:\n{enquiry.message}\n\n"
                f"Gihan Motors Automated Enquiry System"
            )

            try:
                send_mail(
                    subject=email_subject,
                    message=email_message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[settings.DEALERSHIP_CONTACT_EMAIL, enquiry.email],
                    fail_silently=True,
                )
            except Exception:
                pass

            messages.success(
                request,
                f"Thank you, {enquiry.name}! Your enquiry has been emailed to our sales team. We will respond shortly."
            )
            # Reset captcha after successful submission
            set_session_captcha(request)
            return redirect('dealership:enquiry_success')
        else:
            messages.error(request, "There was a problem submitting your enquiry. Please check the CAPTCHA and required fields.")
            set_session_captcha(request)
    else:
        form = EnquiryForm(initial=initial_data, request=request)
        # Generate new CAPTCHA challenge
        set_session_captcha(request)

    captcha_image = request.session.get('captcha_image', '')

    context = {
        'form': form,
        'selected_car': selected_car,
        'captcha_image': captcha_image,
    }
    return render(request, 'dealership/enquiry.html', context)


def enquiry_success_view(request):
    """Enquiry confirmation view."""
    return render(request, 'dealership/enquiry_success.html')


def captcha_refresh_view(request):
    """AJAX endpoint to refresh the CAPTCHA challenge without page reload."""
    image_uri = set_session_captcha(request)
    return JsonResponse({'image': image_uri, 'status': 'ok'})


# -------------------------------------------------------------
# RESTRICTED ADMIN & STAFF AREA
# -------------------------------------------------------------

def staff_login_view(request):
    """Secure login page for dealership staff and administrators."""
    if request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser):
        return redirect('dealership:staff_dashboard')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")
            next_url = request.GET.get('next', reverse('dealership:staff_dashboard'))
            return redirect(next_url)
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()

    return render(request, 'dealership/staff_login.html', {'form': form})


def staff_logout_view(request):
    """Logs out the staff user."""
    logout(request)
    messages.info(request, "You have been logged out of the staff management area.")
    return redirect('dealership:home')


def is_staff_check(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)


@user_passes_test(is_staff_check, login_url='dealership:login')
def staff_dashboard_view(request):
    """
    Restricted staff management dashboard:
    - Overview metrics (Stock, Sold, Bookings, Enquiries)
    - Full inventory management table with toggle sold status, edit, and delete
    - Manage test drive bookings
    - Review customer enquiries
    """
    cars = Car.objects.select_related('make').order_by('-created_at')
    test_drives = TestDriveBooking.objects.select_related('car', 'car__make').order_by('-created_at')[:10]
    enquiries = Enquiry.objects.select_related('car').order_by('-created_at')[:10]

    total_cars = cars.count()
    available_cars = cars.filter(is_sold=False).count()
    sold_cars = cars.filter(is_sold=True).count()
    pending_bookings = TestDriveBooking.objects.filter(status='Pending').count()
    new_enquiries = Enquiry.objects.filter(status='New').count()

    context = {
        'cars': cars,
        'test_drives': test_drives,
        'enquiries': enquiries,
        'total_cars': total_cars,
        'available_cars': available_cars,
        'sold_cars': sold_cars,
        'pending_bookings': pending_bookings,
        'new_enquiries': new_enquiries,
    }
    return render(request, 'dealership/staff_dashboard.html', context)


@user_passes_test(is_staff_check, login_url='dealership:login')
def car_create_view(request):
    """Staff view to add a new car to stock."""
    if request.method == 'POST':
        form = CarForm(request.POST, request.FILES)
        if form.is_valid():
            car = form.save()
            messages.success(request, f"Successfully added {car.display_title} to stock!")
            return redirect('dealership:staff_dashboard')
        else:
            messages.error(request, "Please correct the form errors.")
    else:
        form = CarForm()

    return render(request, 'dealership/car_form.html', {'form': form, 'action_title': 'Add New Vehicle to Stock'})


@user_passes_test(is_staff_check, login_url='dealership:login')
def car_edit_view(request, pk):
    """Staff view to edit an existing car."""
    car = get_object_or_404(Car, pk=pk)
    if request.method == 'POST':
        form = CarForm(request.POST, request.FILES, instance=car)
        if form.is_valid():
            form.save()
            messages.success(request, f"Updated {car.display_title} successfully.")
            return redirect('dealership:staff_dashboard')
        else:
            messages.error(request, "Please correct the errors in the form.")
    else:
        form = CarForm(instance=car)

    return render(request, 'dealership/car_form.html', {
        'form': form,
        'car': car,
        'action_title': f'Edit {car.display_title}'
    })


@user_passes_test(is_staff_check, login_url='dealership:login')
def car_delete_view(request, pk):
    """Staff view to remove a car from stock (delete)."""
    car = get_object_or_404(Car, pk=pk)
    if request.method == 'POST':
        car_title = car.display_title
        car.delete()
        messages.success(request, f"Vehicle '{car_title}' has been removed from stock.")
        return redirect('dealership:staff_dashboard')

    return render(request, 'dealership/car_confirm_delete.html', {'car': car})


@user_passes_test(is_staff_check, login_url='dealership:login')
def car_toggle_sold_view(request, pk):
    """Staff action to mark a car as sold or available."""
    car = get_object_or_404(Car, pk=pk)
    car.is_sold = not car.is_sold
    car.save()

    status_str = "Sold" if car.is_sold else "In Stock (Available)"
    messages.success(request, f"{car.display_title} is now marked as {status_str}.")
    return redirect('dealership:staff_dashboard')


@user_passes_test(is_staff_check, login_url='dealership:login')
def booking_update_status_view(request, pk, status):
    """Staff action to update test drive booking status."""
    booking = get_object_or_404(TestDriveBooking, pk=pk)
    valid_statuses = [s[0] for s in TestDriveBooking.STATUS_CHOICES]
    if status in valid_statuses:
        booking.status = status
        booking.save()
        messages.success(request, f"Booking #{booking.reference_number} status updated to {status}.")
    return redirect('dealership:staff_dashboard')


@user_passes_test(is_staff_check, login_url='dealership:login')
def enquiry_update_status_view(request, pk, status):
    """Staff action to update enquiry status."""
    enquiry = get_object_or_404(Enquiry, pk=pk)
    valid_statuses = [s[0] for s in Enquiry.STATUS_CHOICES]
    if status in valid_statuses:
        enquiry.status = status
        enquiry.save()
        messages.success(request, f"Enquiry #{enquiry.pk} status updated to {status}.")
    return redirect('dealership:staff_dashboard')
