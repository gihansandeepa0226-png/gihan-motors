from django import forms
from django.utils import timezone
from .models import Car, Make, TestDriveBooking, Enquiry
from .captcha_utils import verify_session_captcha


class EnquiryForm(forms.ModelForm):
    captcha = forms.CharField(
        max_length=20,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg text-center fw-bold',
            'placeholder': 'Enter solution',
            'autocomplete': 'off',
            'aria-label': 'CAPTCHA answer'
        }),
        help_text="Solve the security challenge above to verify you are a genuine human visitor."
    )

    class Meta:
        model = Enquiry
        fields = ['car', 'name', 'email', 'phone', 'enquiry_type', 'subject', 'message']
        widgets = {
            'car': forms.Select(attrs={'class': 'form-select'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. John Alexander'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'e.g. john@example.com'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. +94 7700 90007'}),
            'enquiry_type': forms.Select(attrs={'class': 'form-select'}),
            'subject': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Inquiry regarding 2023 Porsche 911'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Please specify your requirements, financing questions, or appointment preferences...'}),
        }

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)
        # Only show unsold cars in dropdown
        self.fields['car'].queryset = Car.objects.all().order_by('make__name', 'model')
        self.fields['car'].required = False
        self.fields['car'].empty_label = "-- General Enquiry (No Specific Vehicle) --"

    def clean_captcha(self):
        user_input = self.cleaned_data.get('captcha')
        if not self.request:
            raise forms.ValidationError("CAPTCHA verification could not be completed. Please reload the form and try again.")
        if not verify_session_captcha(self.request, user_input):
            raise forms.ValidationError("Incorrect CAPTCHA solution. Please check the challenge and try again.")
        return user_input


class TestDriveBookingForm(forms.ModelForm):
    class Meta:
        model = TestDriveBooking
        fields = ['car', 'full_name', 'email', 'phone', 'booking_date', 'time_slot', 'has_valid_license', 'special_requests']
        widgets = {
            'car': forms.Select(attrs={'class': 'form-select'}),
            'full_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'name@example.com'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+94 7700 90012'}),
            'booking_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'time_slot': forms.Select(attrs={'class': 'form-select'}),
            'has_valid_license': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'special_requests': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Any specific routes, motorway trial, or questions for our specialists...'}),
        }

    def __init__(self, *args, **kwargs):
        available_only = kwargs.pop('available_only', True)
        super().__init__(*args, **kwargs)
        if available_only:
            self.fields['car'].queryset = Car.objects.filter(is_sold=False).order_by('make__name', 'model')
        else:
            self.fields['car'].queryset = Car.objects.all().order_by('make__name', 'model')

    def clean_booking_date(self):
        booking_date = self.cleaned_data.get('booking_date')
        if booking_date and booking_date < timezone.now().date():
            raise forms.ValidationError("Test drive appointment date cannot be in the past. Please choose today or an upcoming date.")
        return booking_date

    def clean_has_valid_license(self):
        valid = self.cleaned_data.get('has_valid_license')
        if not valid:
            raise forms.ValidationError("A valid full driving licence is required for all unaccompanied or guided test drives.")
        return valid


class CarForm(forms.ModelForm):
    """
    Form for site administrators to add or edit cars in stock.
    Includes Make, Model, Year, Price, Mileage, Image, Specs, and Sold status.
    """
    class Meta:
        model = Car
        fields = [
            'make', 'model', 'year', 'price', 'mileage', 'body_type',
            'transmission', 'fuel_type', 'engine', 'power_bhp',
            'exterior_color', 'interior_color', 'doors', 'seats',
            'vin', 'description', 'key_features', 'image',
            'is_sold', 'is_featured'
        ]
        widgets = {
            'make': forms.Select(attrs={'class': 'form-select'}),
            'model': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Taycan 4S / M3 Competition'}),
            'year': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '2024'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '24,500,000.00', 'step': '100'}),
            'mileage': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '12500'}),
            'body_type': forms.Select(attrs={'class': 'form-select'}),
            'transmission': forms.Select(attrs={'class': 'form-select'}),
            'fuel_type': forms.Select(attrs={'class': 'form-select'}),
            'engine': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 3.0L Straight-Six Turbo / Dual Motor'}),
            'power_bhp': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '503'}),
            'exterior_color': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Isle of Man Green'}),
            'interior_color': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Silverstone Merino Leather'}),
            'doors': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '4'}),
            'seats': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '5'}),
            'vin': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. WBA33AY05PFP12345'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Comprehensive vehicle background, service history, and condition summary...'}),
            'key_features': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Head-Up Display, Carbon Exterior Package, Heated Steering Wheel, Laserlights'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'is_sold': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_featured': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

