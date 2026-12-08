import io
import datetime
from decimal import Decimal
from unittest.mock import patch
from PIL import Image

from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth.models import User
from django.core import mail

from .models import Make, Car, TestDriveBooking, Enquiry
from .forms import EnquiryForm, TestDriveBookingForm, CarForm
from .captcha_utils import generate_captcha, set_session_captcha, verify_session_captcha


def create_dummy_image():
    """Helper to generate a lightweight in-memory image for file uploads in tests."""
    file = io.BytesIO()
    image = Image.new('RGB', (100, 100), color=(11, 43, 32))
    image.save(file, 'jpeg')
    file.seek(0)
    return SimpleUploadedFile('test_photo.jpg', file.read(), content_type='image/jpeg')


# ==============================================================================
# 1. UNIT TESTS: MODELS
# ==============================================================================
class ModelUnitTests(TestCase):
    def setUp(self):
        self.make = Make.objects.create(name='Porsche', country_of_origin='Germany')
        self.car = Car.objects.create(
            make=self.make,
            model='911 GT3',
            year=2023,
            price=Decimal('155000.00'),
            mileage=3200,
            body_type='Coupe',
            transmission='Automatic',
            fuel_type='Petrol',
            engine='4.0L Naturally Aspirated Boxer-6',
            power_bhp=502,
            exterior_color='Shark Blue',
            interior_color='Black Leather / Race-Tex',
            description='Pure motorsport heritage.',
            key_features='Chrono Package, Carbon Bucket Seats, Ceramic Brakes',
            image=create_dummy_image(),
            is_sold=False,
            is_featured=True,
        )

    def test_make_creation_and_slug(self):
        self.assertEqual(str(self.make), 'Porsche')
        self.assertEqual(self.make.slug, 'porsche')
        self.assertEqual(self.make.total_cars, 1)
        self.assertEqual(self.make.in_stock_cars, 1)

    def test_car_properties_and_methods(self):
        self.assertEqual(str(self.car), '2023 Porsche 911 GT3')
        self.assertEqual(self.car.display_title, 'Porsche 911 GT3')
        self.assertTrue(self.car.is_available)
        self.assertGreater(self.car.monthly_finance_estimate, 0)

        features = self.car.get_features_list()
        self.assertEqual(len(features), 3)
        self.assertIn('Chrono Package', features)

    def test_car_mark_sold(self):
        self.car.is_sold = True
        self.car.save()
        self.assertFalse(self.car.is_available)
        self.assertEqual(self.make.in_stock_cars, 0)
        self.assertEqual(self.make.total_cars, 1)

    def test_test_drive_booking_model(self):
        booking = TestDriveBooking.objects.create(
            car=self.car,
            full_name='Arthur Pendelton',
            email='arthur@example.com',
            phone='+447700900111',
            booking_date=timezone.now().date() + datetime.timedelta(days=3),
            time_slot='11:00 AM',
            has_valid_license=True,
            status='Pending'
        )
        self.assertTrue(booking.reference_number.startswith('TD-'))
        self.assertIn('Arthur Pendelton', str(booking))

    def test_enquiry_model(self):
        enquiry = Enquiry.objects.create(
            car=self.car,
            name='Eleanor Vance',
            email='eleanor@example.com',
            phone='+447700900222',
            subject='Trade-in inquiry',
            enquiry_type='Part Exchange',
            message='Would like to trade my Cayman GTS.'
        )
        self.assertEqual(enquiry.status, 'New')
        self.assertIn('Eleanor Vance', str(enquiry))


# ==============================================================================
# 2. UNIT TESTS: CAPTCHA UTILITY & FORMS
# ==============================================================================
class CaptchaAndFormsUnitTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.make = Make.objects.create(name='BMW')
        self.car = Car.objects.create(
            make=self.make,
            model='M3',
            year=2024,
            price=Decimal('75000.00'),
            mileage=5000,
            image=create_dummy_image(),
            description='High performance saloon'
        )

    def test_generate_captcha_math(self):
        data_uri, answer = generate_captcha(challenge_type='math')
        self.assertTrue(data_uri.startswith('data:image/png;base64,'))
        self.assertTrue(answer.isdigit())

    def test_session_captcha_verification(self):
        # Initialize session via client request
        session = self.client.session
        session['init'] = True
        session.save()

        # Create a mock request with session
        class MockRequest:
            def __init__(self, s):
                self.session = s

        mock_req = MockRequest(session)
        uri = set_session_captcha(mock_req)
        self.assertTrue(uri.startswith('data:image/png;base64,'))

        # Test with wrong input
        self.assertFalse(verify_session_captcha(mock_req, 'wrong_999999'))

    def test_session_captcha_can_only_be_used_once(self):
        session = self.client.session

        class MockRequest:
            def __init__(self, request_session):
                self.session = request_session

        mock_req = MockRequest(session)
        with patch(
            'dealership.captcha_utils.generate_captcha',
            return_value=('data:image/png;base64,test', '42')
        ):
            set_session_captcha(mock_req)

        self.assertTrue(verify_session_captcha(mock_req, '42'))
        self.assertFalse(verify_session_captcha(mock_req, '42'))

    def test_test_drive_form_validation(self):
        # Valid test drive
        valid_data = {
            'car': self.car.pk,
            'full_name': 'Sir David Sterling',
            'email': 'david@example.com',
            'phone': '+44 7700 900555',
            'booking_date': timezone.now().date() + datetime.timedelta(days=2),
            'time_slot': '11:00 AM',
            'has_valid_license': True,
            'special_requests': 'Comfort route please',
        }
        form = TestDriveBookingForm(data=valid_data)
        self.assertTrue(form.is_valid())

        # Invalid date: past date should fail
        invalid_data = valid_data.copy()
        invalid_data['booking_date'] = timezone.now().date() - datetime.timedelta(days=2)
        form_past = TestDriveBookingForm(data=invalid_data)
        self.assertFalse(form_past.is_valid())
        self.assertIn('booking_date', form_past.errors)

        # Invalid: license unchecked
        no_license_data = valid_data.copy()
        no_license_data['has_valid_license'] = False
        form_no_lic = TestDriveBookingForm(data=no_license_data)
        self.assertFalse(form_no_lic.is_valid())
        self.assertIn('has_valid_license', form_no_lic.errors)


# ==============================================================================
# 3. FUNCTIONAL TESTS: PUBLIC WEB VIEWS & BROWSING
# ==============================================================================
class PublicViewsFunctionalTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.porsche_make = Make.objects.create(name='Porsche')
        self.mercedes_make = Make.objects.create(name='Mercedes-Benz')

        # Car 1: Available Porsche Coupe, Price Rs.100,000
        self.car1 = Car.objects.create(
            make=self.porsche_make,
            model='911 Turbo',
            year=2023,
            price=Decimal('100000.00'),
            mileage=5000,
            body_type='Coupe',
            transmission='Automatic',
            fuel_type='Petrol',
            image=create_dummy_image(),
            description='Supercar performance',
            is_sold=False,
            is_featured=True,
        )

        # Car 2: Available Mercedes SUV, Price Rs.60,000
        self.car2 = Car.objects.create(
            make=self.mercedes_make,
            model='GLE 450',
            year=2022,
            price=Decimal('60000.00'),
            mileage=18000,
            body_type='SUV',
            transmission='Automatic',
            fuel_type='Hybrid',
            image=create_dummy_image(),
            description='Family luxury SUV',
            is_sold=False,
            is_featured=False,
        )

        # Car 3: Sold Porsche, Price Rs.140,000
        self.car3 = Car.objects.create(
            make=self.porsche_make,
            model='GT3 RS',
            year=2024,
            price=Decimal('140000.00'),
            mileage=1200,
            body_type='Coupe',
            transmission='Automatic',
            fuel_type='Petrol',
            image=create_dummy_image(),
            description='Track weapon',
            is_sold=True,  # SOLD
            is_featured=False,
        )

    def test_home_page_loads(self):
        response = self.client.get(reverse('dealership:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'GIHAN MOTORS')
        self.assertContains(response, '911 Turbo')
        self.assertContains(response, 'Porsche')

    def test_car_list_browse_all_stock(self):
        response = self.client.get(reverse('dealership:car_list'))
        self.assertEqual(response.status_code, 200)
        # Default availability is 'available' (unsold)
        self.assertContains(response, '911 Turbo')
        self.assertContains(response, 'GLE 450')
        self.assertNotContains(response, 'GT3 RS')  # Sold car hidden by default

    def test_filter_by_make(self):
        # Filter by Porsche
        response = self.client.get(reverse('dealership:car_list'), {'make': 'porsche'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '911 Turbo')
        self.assertNotContains(response, 'GLE 450')

    def test_filter_by_price_range(self):
        # Filter price Rs.50,000 to Rs.70,000
        response = self.client.get(reverse('dealership:car_list'), {
            'min_price': '50000',
            'max_price': '70000'
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'GLE 450')
        self.assertNotContains(response, '911 Turbo')

    def test_combined_multiple_filters(self):
        # Filter by make + price + body_type
        response = self.client.get(reverse('dealership:car_list'), {
            'make': 'mercedes-benz',
            'max_price': '80000',
            'body_type': 'SUV'
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'GLE 450')
        self.assertNotContains(response, '911 Turbo')

    def test_sort_by_price_ascending_and_descending(self):
        # Sort price_asc: GLE 450 (Rs.60k) before 911 Turbo (Rs.100k)
        response_asc = self.client.get(reverse('dealership:car_list'), {'sort': 'price_asc'})
        cars_asc = list(response_asc.context['cars'])
        self.assertEqual(cars_asc[0].model, 'GLE 450')
        self.assertEqual(cars_asc[1].model, '911 Turbo')

        # Sort price_desc: 911 Turbo (Rs.100k) before GLE 450 (Rs.60k)
        response_desc = self.client.get(reverse('dealership:car_list'), {'sort': 'price_desc'})
        cars_desc = list(response_desc.context['cars'])
        self.assertEqual(cars_desc[0].model, '911 Turbo')
        self.assertEqual(cars_desc[1].model, 'GLE 450')

    def test_view_sold_archive(self):
        response = self.client.get(reverse('dealership:car_list'), {'availability': 'sold'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'GT3 RS')
        self.assertNotContains(response, 'GLE 450')

    def test_car_detail_view(self):
        response = self.client.get(reverse('dealership:car_detail', kwargs={'pk': self.car1.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '911 Turbo')
        self.assertContains(response, 'Supercar performance')
        self.assertContains(response, 'Finance Estimator')

    def test_car_detail_404(self):
        response = self.client.get(reverse('dealership:car_detail', kwargs={'pk': 99999}))
        self.assertEqual(response.status_code, 404)


# ==============================================================================
# 4. FUNCTIONAL TESTS: TEST DRIVES & ENQUIRIES WITH CAPTCHA & EMAIL
# ==============================================================================
class TestDriveAndEnquiryFunctionalTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.make = Make.objects.create(name='Aston Martin')
        self.car = Car.objects.create(
            make=self.make,
            model='Vantage',
            year=2024,
            price=Decimal('125000.00'),
            mileage=2100,
            image=create_dummy_image(),
            description='Sports GT'
        )

    def test_test_drive_booking_flow(self):
        # 1. GET booking page
        response = self.client.get(reverse('dealership:test_drive') + f'?car_id={self.car.pk}')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Aston Martin')

        # 2. POST valid booking
        future_date = timezone.now().date() + datetime.timedelta(days=5)
        post_data = {
            'car': self.car.pk,
            'full_name': 'Lady Beatrice Montgomery',
            'email': 'beatrice@example.com',
            'phone': '+44 7700 900888',
            'booking_date': future_date.strftime('%Y-%m-%d'),
            'time_slot': '01:30 PM',
            'has_valid_license': True,
            'special_requests': 'Please arrange motorway section',
        }
        post_resp = self.client.post(reverse('dealership:test_drive'), post_data)
        self.assertEqual(post_resp.status_code, 302)

        # Check booking created in database
        booking = TestDriveBooking.objects.get(email='beatrice@example.com')
        self.assertEqual(booking.car, self.car)
        self.assertTrue(booking.reference_number.startswith('TD-'))

    def test_enquiry_page_displays_captcha(self):
        response = self.client.get(reverse('dealership:enquiry'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Security Verification (CAPTCHA)')
        self.assertContains(response, 'data:image/png;base64,')

    @patch('dealership.views.send_mail')
    def test_enquiry_submission_with_invalid_captcha_fails(self, send_mail_mock):
        # Initialize captcha
        self.client.get(reverse('dealership:enquiry'))

        post_data = {
            'name': 'Spam Bot 3000',
            'email': 'bot@spammer.org',
            'phone': '+123456789',
            'subject': 'Spam subject',
            'enquiry_type': 'General',
            'message': 'Buy cheap crypto now',
            'captcha': 'WRONG_ANSWER_999',
        }
        response = self.client.post(reverse('dealership:enquiry'), post_data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Incorrect CAPTCHA solution')
        # Ensure no enquiry was saved
        self.assertEqual(Enquiry.objects.filter(email='bot@spammer.org').count(), 0)
        send_mail_mock.assert_not_called()

    @patch('dealership.views.send_mail')
    def test_enquiry_submission_with_valid_captcha_saves_and_sends_email(self, send_mail_mock):
        with patch(
            'dealership.captcha_utils.generate_captcha',
            return_value=('data:image/png;base64,test', '42')
        ):
            self.client.get(reverse('dealership:enquiry'))
            response = self.client.post(reverse('dealership:enquiry'), {
                'name': 'Customer One',
                'email': 'customer@example.com',
                'phone': '+94123456789',
                'enquiry_type': 'General',
                'subject': 'Vehicle enquiry',
                'message': 'Please contact me about your inventory.',
                'captcha': '42',
            })

        self.assertRedirects(response, reverse('dealership:enquiry_success'))
        self.assertTrue(Enquiry.objects.filter(email='customer@example.com').exists())
        send_mail_mock.assert_called_once()

    def test_captcha_refresh_endpoint(self):
        response = self.client.get(reverse('dealership:captcha_refresh'))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data.get('status'), 'ok')
        self.assertTrue(data.get('image').startswith('data:image/png;base64,'))


# ==============================================================================
# 5. FUNCTIONAL TESTS: RESTRICTED ADMIN & STAFF OPERATIONS
# ==============================================================================
class StaffAdminFunctionalTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_user = User.objects.create_superuser(
            username='admin_tester',
            email='admin@test.com',
            password='TestPassword2026!'
        )
        self.make = Make.objects.create(name='Ferrari')
        self.car = Car.objects.create(
            make=self.make,
            model='Roma',
            year=2023,
            price=Decimal('175000.00'),
            mileage=3500,
            image=create_dummy_image(),
            description='Grand touring coupe',
            is_sold=False
        )

    def test_unauthenticated_staff_access_redirects_to_login(self):
        # Trying to access dashboard without logging in
        response = self.client.get(reverse('dealership:staff_dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('dealership:login'), response.url)

    def test_staff_login_and_dashboard_access(self):
        # 1. Login with bad password
        bad_login = self.client.post(reverse('dealership:login'), {
            'username': 'admin_tester',
            'password': 'wrong_password'
        })
        self.assertEqual(bad_login.status_code, 200)
        self.assertContains(bad_login, 'Invalid username or password')

        # 2. Login with correct password
        good_login = self.client.post(reverse('dealership:login'), {
            'username': 'admin_tester',
            'password': 'TestPassword2026!'
        })
        self.assertEqual(good_login.status_code, 302)

        # 3. Check dashboard access
        dash_response = self.client.get(reverse('dealership:staff_dashboard'))
        self.assertEqual(dash_response.status_code, 200)
        self.assertContains(dash_response, 'Showroom Management Portal')
        self.assertContains(dash_response, 'Roma')

    def test_admin_add_new_car_to_stock(self):
        self.client.login(username='admin_tester', password='TestPassword2026!')

        new_car_data = {
            'make': self.make.pk,
            'model': '296 GTB Hybrid',
            'year': 2024,
            'price': '245000.00',
            'mileage': 800,
            'body_type': 'Coupe',
            'transmission': 'Automatic',
            'fuel_type': 'Hybrid',
            'engine': '3.0L Twin-Turbo V6 Hybrid',
            'power_bhp': 819,
            'exterior_color': 'Rosso Corsa',
            'interior_color': 'Crema Leather',
            'doors': 2,
            'seats': 2,
            'vin': 'ZFF93HSA00019284',
            'description': 'Hybrid supercar with blistering acceleration.',
            'key_features': 'Scuderia Shields, Carbon Racing Seats',
            'image': create_dummy_image(),
            'is_sold': False,
            'is_featured': True,
        }

        response = self.client.post(reverse('dealership:car_create'), new_car_data)
        self.assertEqual(response.status_code, 302)
        # Check car created
        self.assertTrue(Car.objects.filter(model='296 GTB Hybrid').exists())

    def test_admin_mark_car_as_sold(self):
        self.client.login(username='admin_tester', password='TestPassword2026!')

        # Initial: is_sold is False
        self.assertFalse(self.car.is_sold)

        # Toggle sold status
        response = self.client.get(reverse('dealership:car_toggle_sold', kwargs={'pk': self.car.pk}))
        self.assertEqual(response.status_code, 302)

        self.car.refresh_from_db()
        self.assertTrue(self.car.is_sold)

        # Toggle back to available
        self.client.get(reverse('dealership:car_toggle_sold', kwargs={'pk': self.car.pk}))
        self.car.refresh_from_db()
        self.assertFalse(self.car.is_sold)

    def test_admin_remove_car_from_stock(self):
        self.client.login(username='admin_tester', password='TestPassword2026!')

        car_id = self.car.pk
        # POST to delete
        response = self.client.post(reverse('dealership:car_delete', kwargs={'pk': car_id}))
        self.assertEqual(response.status_code, 302)

        # Verify car is removed from database
        self.assertFalse(Car.objects.filter(pk=car_id).exists())
