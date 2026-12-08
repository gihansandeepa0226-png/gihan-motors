import uuid
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.core.validators import MinValueValidator, MaxValueValidator


class Make(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Manufacturer / Make")
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    country_of_origin = models.CharField(max_length=100, blank=True, verbose_name="Origin")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name = "Make"
        verbose_name_plural = "Makes"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    @property
    def total_cars(self):
        return self.cars.count()

    @property
    def in_stock_cars(self):
        return self.cars.filter(is_sold=False).count()


class Car(models.Model):
    BODY_TYPES = [
        ('Sedan', 'Sedan / Saloon'),
        ('SUV', 'Luxury SUV'),
        ('Coupe', 'Grand Tourer / Coupe'),
        ('Convertible', 'Convertible / Roadster'),
        ('Hatchback', 'Hot Hatch / Compact'),
        ('Estate', 'Estate / Wagon'),
    ]

    TRANSMISSIONS = [
        ('Automatic', 'Automatic / Dual-Clutch'),
        ('Manual', 'Manual'),
        ('Semi-Automatic', 'Tiptronic / Semi-Automatic'),
    ]

    FUEL_TYPES = [
        ('Petrol', 'Petrol'),
        ('Diesel', 'Diesel'),
        ('Hybrid', 'Plug-in Hybrid (PHEV) / Hybrid'),
        ('Electric', 'All-Electric (BEV)'),
    ]

    make = models.ForeignKey(Make, on_delete=models.CASCADE, related_name='cars', verbose_name="Make")
    model = models.CharField(max_length=120, verbose_name="Model & Trim")
    year = models.PositiveIntegerField(
        validators=[MinValueValidator(1980), MaxValueValidator(2030)],
        verbose_name="Model Year"
    )
    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        verbose_name="Price (Rs.)"
    )
    mileage = models.PositiveIntegerField(verbose_name="Mileage (Miles)")
    body_type = models.CharField(max_length=40, choices=BODY_TYPES, default='SUV')
    transmission = models.CharField(max_length=40, choices=TRANSMISSIONS, default='Automatic')
    fuel_type = models.CharField(max_length=40, choices=FUEL_TYPES, default='Petrol')
    engine = models.CharField(max_length=100, blank=True, verbose_name="Engine Specification (e.g. 3.0L V6 Turbo)")
    power_bhp = models.PositiveIntegerField(null=True, blank=True, verbose_name="BHP")
    exterior_color = models.CharField(max_length=50, default='Obsidian Black')
    interior_color = models.CharField(max_length=50, default='Perforated Leather')
    doors = models.PositiveSmallIntegerField(default=5)
    seats = models.PositiveSmallIntegerField(default=5)
    vin = models.CharField(max_length=50, blank=True, verbose_name="VIN / Stock Reference")
    description = models.TextField(verbose_name="Vehicle Description & Overview")
    key_features = models.TextField(
        blank=True,
        help_text="Enter key vehicle options separated by commas or lines (e.g., Panoramic Roof, Burmester Audio, HUD, Adaptive Cruise)",
        verbose_name="Key Features"
    )
    image = models.ImageField(upload_to='cars/', verbose_name="Main Photograph")
    is_sold = models.BooleanField(
        default=False,
        verbose_name="Mark as Sold",
        help_text="Check to mark this vehicle as sold."
    )
    is_featured = models.BooleanField(
        default=False,
        verbose_name="Featured Showcase",
        help_text="Display on the home page showcase section."
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Car"
        verbose_name_plural = "Cars"

    def __str__(self):
        return f"{self.year} {self.make.name} {self.model}"

    def get_absolute_url(self):
        return reverse('dealership:car_detail', kwargs={'pk': self.pk})

    @property
    def display_title(self):
        return f"{self.make.name} {self.model}"

    @property
    def is_available(self):
        return not self.is_sold

    @property
    def monthly_finance_estimate(self):
        """
        Estimated monthly finance repayment (e.g., 10% deposit, 48 months at 6.9% APR).
        Simple indicative calculation for dealership customer.
        """
        try:
            principal = float(self.price) * 0.90
            months = 48
            monthly_rate = 0.069 / 12
            monthly = (principal * (monthly_rate * ((1 + monthly_rate) ** months))) / (((1 + monthly_rate) ** months) - 1)
            return round(monthly, 2)
        except Exception:
            return round(float(self.price) / 48, 2)

    def get_features_list(self):
        """Splits the comma or newline separated features into a clean list."""
        if not self.key_features:
            return []
        items = [f.strip() for f in self.key_features.replace('\n', ',').split(',') if f.strip()]
        return items


class TestDriveBooking(models.Model):
    TIME_SLOTS = [
        ('09:30 AM', 'Morning - 09:30 AM'),
        ('11:00 AM', 'Morning - 11:00 AM'),
        ('01:30 PM', 'Afternoon - 01:30 PM'),
        ('03:30 PM', 'Afternoon - 03:30 PM'),
        ('05:00 PM', 'Evening - 05:00 PM'),
    ]

    STATUS_CHOICES = [
        ('Pending', 'Pending Confirmation'),
        ('Confirmed', 'Confirmed Appointment'),
        ('Completed', 'Test Drive Completed'),
        ('Cancelled', 'Cancelled'),
    ]

    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='test_drives', verbose_name="Vehicle")
    full_name = models.CharField(max_length=150, verbose_name="Full Name")
    email = models.EmailField(verbose_name="Email Address")
    phone = models.CharField(max_length=30, verbose_name="Contact Number")
    booking_date = models.DateField(verbose_name="Preferred Date")
    time_slot = models.CharField(max_length=30, choices=TIME_SLOTS, default='11:00 AM', verbose_name="Preferred Time")
    has_valid_license = models.BooleanField(
        default=True,
        verbose_name="Holds Full Valid Driving Licence",
        help_text="Required for on-road test driving."
    )
    special_requests = models.TextField(blank=True, verbose_name="Special Notes / Questions")
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='Pending')
    reference_number = models.CharField(max_length=32, unique=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-booking_date', '-created_at']
        verbose_name = "Test Drive Booking"
        verbose_name_plural = "Test Drive Bookings"

    def save(self, *args, **kwargs):
        if not self.reference_number:
            self.reference_number = f"TD-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"[{self.reference_number}] {self.full_name} - {self.car.display_title} ({self.booking_date})"


class Enquiry(models.Model):
    ENQUIRY_TYPES = [
        ('General', 'General Dealership Enquiry'),
        ('Vehicle Info', 'Specific Vehicle Information'),
        ('Pricing & Finance', 'Pricing & Vehicle Financing'),
        ('Part Exchange', 'Part Exchange / Trade-In Valuation'),
        ('Aftersales', 'Warranty & Aftersales Service'),
    ]

    STATUS_CHOICES = [
        ('New', 'New Enquiry'),
        ('In Progress', 'In Review / Follow-up'),
        ('Responded', 'Customer Responded'),
        ('Closed', 'Resolved / Closed'),
    ]

    car = models.ForeignKey(
        Car,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='enquiries',
        verbose_name="Associated Vehicle (Optional)"
    )
    name = models.CharField(max_length=150, verbose_name="Your Name")
    email = models.EmailField(verbose_name="Email Address")
    phone = models.CharField(max_length=30, verbose_name="Phone Number")
    subject = models.CharField(max_length=200, verbose_name="Subject")
    enquiry_type = models.CharField(max_length=40, choices=ENQUIRY_TYPES, default='General', verbose_name="Enquiry Category")
    message = models.TextField(verbose_name="Your Message")
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='New')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Customer Enquiry"
        verbose_name_plural = "Customer Enquiries"

    def __str__(self):
        return f"Enquiry #{self.pk} - {self.name}: {self.subject}"
