from django.urls import path
from . import views

app_name = 'dealership'

urlpatterns = [
    # Public Client Facing Views
    path('', views.home_view, name='home'),
    path('cars/', views.car_list_view, name='car_list'),
    path('cars/<int:pk>/', views.car_detail_view, name='car_detail'),
    path('test-drive/', views.test_drive_view, name='test_drive'),
    path('test-drive/confirmation/<str:ref>/', views.test_drive_success_view, name='test_drive_success'),
    path('enquiry/', views.enquiry_view, name='enquiry'),
    path('enquiry/success/', views.enquiry_success_view, name='enquiry_success'),
    path('api/captcha-refresh/', views.captcha_refresh_view, name='captcha_refresh'),

    # Restricted Admin & Staff Views
    path('staff/login/', views.staff_login_view, name='login'),
    path('staff/logout/', views.staff_logout_view, name='logout'),
    path('staff/dashboard/', views.staff_dashboard_view, name='staff_dashboard'),
    path('staff/cars/add/', views.car_create_view, name='car_create'),
    path('staff/cars/<int:pk>/edit/', views.car_edit_view, name='car_edit'),
    path('staff/cars/<int:pk>/delete/', views.car_delete_view, name='car_delete'),
    path('staff/cars/<int:pk>/toggle-sold/', views.car_toggle_sold_view, name='car_toggle_sold'),
    path('staff/bookings/<int:pk>/status/<str:status>/', views.booking_update_status_view, name='booking_update_status'),
    path('staff/enquiries/<int:pk>/status/<str:status>/', views.enquiry_update_status_view, name='enquiry_update_status'),
]

