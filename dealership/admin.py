from django.contrib import admin
from django.utils.html import format_html
from .models import Make, Car, TestDriveBooking, Enquiry


@admin.register(Make)
class MakeAdmin(admin.ModelAdmin):
    list_display = ('name', 'country_of_origin', 'total_cars_count', 'created_at')
    search_fields = ('name', 'country_of_origin')
    prepopulated_fields = {'slug': ('name',)}

    def total_cars_count(self, obj):
        return obj.cars.count()
    total_cars_count.short_description = "Vehicles in Stock"


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ('image_thumbnail', 'display_title', 'year', 'formatted_price', 'mileage', 'fuel_type', 'transmission', 'is_sold', 'is_featured', 'created_at')
    list_filter = ('is_sold', 'is_featured', 'make', 'body_type', 'transmission', 'fuel_type', 'year')
    search_fields = ('model', 'make__name', 'vin', 'description', 'exterior_color')
    list_editable = ('is_sold', 'is_featured')
    readonly_fields = ('created_at', 'updated_at', 'image_preview')
    actions = ['mark_as_sold', 'mark_as_available']

    fieldsets = (
        ('Manufacturer & Model Info', {
            'fields': ('make', 'model', 'year', 'vin')
        }),
        ('Pricing & Inventory Status', {
            'fields': ('price', 'is_sold', 'is_featured')
        }),
        ('Technical Specifications', {
            'fields': ('mileage', 'body_type', 'transmission', 'fuel_type', 'engine', 'power_bhp')
        }),
        ('Styling & Dimensions', {
            'fields': ('exterior_color', 'interior_color', 'doors', 'seats')
        }),
        ('Media & Imagery', {
            'fields': ('image', 'image_preview')
        }),
        ('Detailed Descriptions & Options', {
            'fields': ('key_features', 'description')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def formatted_price(self, obj):
        return f"Rs. {obj.price:,.2f}"
    formatted_price.short_description = "Price"
    formatted_price.admin_order_field = 'price'

    def image_thumbnail(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="width: 70px; height: 48px; object-fit: cover; border-radius: 4px; border: 1px solid #ddd;" />', obj.image.url)
        return format_html('<span style="color: #999;">No Image</span>')
    image_thumbnail.short_description = "Photo"

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="max-width: 320px; border-radius: 6px; box-shadow: 0 2px 8px rgba(0,0,0,0.15);" />', obj.image.url)
        return "Upload an image to see preview."
    image_preview.short_description = "Image Preview"

    def sold_badge(self, obj):
        if obj.is_sold:
            return format_html('<span style="background-color: #dc3545; color: white; padding: 3px 8px; border-radius: 4px; font-weight: bold; font-size: 11px;">SOLD</span>')
        return format_html('<span style="background-color: #198754; color: white; padding: 3px 8px; border-radius: 4px; font-weight: bold; font-size: 11px;">AVAILABLE</span>')
    sold_badge.short_description = "Stock Status"
    sold_badge.admin_order_field = 'is_sold'

    def featured_badge(self, obj):
        if obj.is_featured:
            return format_html('<span style="color: #ffc107; font-size: 16px;">★ Featured</span>')
        return "-"
    featured_badge.short_description = "Showcase"

    @admin.action(description="Mark selected cars as SOLD")
    def mark_as_sold(self, request, queryset):
        updated = queryset.update(is_sold=True)
        self.message_user(request, f"{updated} vehicle(s) successfully marked as SOLD.")

    @admin.action(description="Mark selected cars as AVAILABLE (In Stock)")
    def mark_as_available(self, request, queryset):
        updated = queryset.update(is_sold=False)
        self.message_user(request, f"{updated} vehicle(s) successfully marked as AVAILABLE.")


@admin.register(TestDriveBooking)
class TestDriveBookingAdmin(admin.ModelAdmin):
    list_display = ('reference_number', 'full_name', 'car', 'booking_date', 'time_slot', 'phone', 'status_badge', 'created_at')
    list_filter = ('status', 'booking_date', 'time_slot', 'has_valid_license')
    search_fields = ('reference_number', 'full_name', 'email', 'phone', 'car__model', 'car__make__name')
    readonly_fields = ('reference_number', 'created_at')

    def status_badge(self, obj):
        colors = {
            'Pending': '#ffc107',
            'Confirmed': '#0d6efd',
            'Completed': '#198754',
            'Cancelled': '#6c757d',
        }
        color = colors.get(obj.status, '#6c757d')
        text_color = '#000' if obj.status == 'Pending' else '#fff'
        return format_html(
            '<span style="background-color: {}; color: {}; padding: 3px 8px; border-radius: 4px; font-weight: bold; font-size: 11px;">{}</span>',
            color, text_color, obj.status
        )
    status_badge.short_description = "Status"


@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'email', 'enquiry_type', 'subject', 'car', 'status_badge', 'created_at')
    list_filter = ('status', 'enquiry_type', 'created_at')
    search_fields = ('name', 'email', 'phone', 'subject', 'message')
    readonly_fields = ('created_at',)

    def status_badge(self, obj):
        colors = {
            'New': '#dc3545',
            'In Progress': '#ffc107',
            'Responded': '#0d6efd',
            'Closed': '#198754',
        }
        color = colors.get(obj.status, '#6c757d')
        text_color = '#000' if obj.status in ['Pending', 'In Progress'] else '#fff'
        return format_html(
            '<span style="background-color: {}; color: {}; padding: 3px 8px; border-radius: 4px; font-weight: bold; font-size: 11px;">{}</span>',
            color, text_color, obj.status
        )
    status_badge.short_description = "Status"
