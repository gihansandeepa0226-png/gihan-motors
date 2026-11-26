# Gihan Motors - Prestige & Luxury Dealership Platform
**Web Programming Coursework - Scenario 1: Car Dealership**  
**Showroom Address:** No: 215 E, Kandalanda, Homagama  
**Contact Telephone:** 078 135 6017  

A full-stack, responsive, and secure automotive dealership web application built using the **Django Framework** and **SQLite3**, crafted with a distinctive British Racing Green (`#0B2B20`) and Liquid Champagne Gold (`#C59B3F`) heritage luxury automotive aesthetic.

---

## 🌟 Key Features & Requirements Matrix

### 1. Basic Functionality
- **Home & Navigation:** Refined responsive layout with navigation header, luxury hero banner, quick search widget, brand makes showcase, featured vehicle cards, and trust pillars.
- **Browse Inventory:** Comprehensive vehicle gallery with high-resolution imagery, technical specs, price tags, and monthly finance estimates (`/cars/`).
- **Browse by Make:** Filter vehicles by manufacturer with live inventory counts.
- **Price Range Filter:** Filter stock by minimum and maximum budget ranges.
- **General & Specific Enquiries:** Contact form (`/enquiry/`) with **tamper-proof visual CAPTCHA**, automated email dispatch, and database logging.
- **Secure Admin Authentication:** Access restricted to authorized personnel via custom staff portal (`/staff/login/`) and standard Django admin (`/admin/`).
- **Add New Vehicles:** Staff can add new cars including make, model, year, price, mileage, technical specifications, and photo upload (`/staff/cars/add/`).

### 2. Additional Functionality
- **Test Drive Booking:** Customers can book a road trial for a specific vehicle on a specific day with future date validation, time slot selection, and unique reference codes (`TD-XXXXXXXX`) (`/test-drive/`).
- **Combined Multi-Filtering:** Simultaneous filtering by Make, Price Range, Body Style, Transmission, Fuel Type, and keyword search.
- **Price Sorting:** Sort results by Price (Low to High / High to Low), Model Year, and Mileage.
- **Mark Cars as Sold:** 1-click status toggle in the Staff Dashboard (`/staff/dashboard/`) and Django admin; sold cars display a distinct ribbon and are excluded from test drive bookings.
- **Remove Cars from Stock:** Secure deletion flow with confirmation dialog (`/staff/cars/<id>/delete/`).
- **Interactive Finance Estimator:** Real-time loan calculator with slider controls for deposit and agreement duration (24-60 months).

---

## 🔑 Administrative & Superuser Credentials

| Role | Username | Password | Access Portal |
|---|---|---|---|
| **System Superuser / Admin** | `admin` | `AdminPassword2026!` | `/admin/` and `/staff/login/` |
| **Sales Desk Staff** | `sales_manager` | `ManagerPass2026!` | `/staff/login/` |

---

## 🚀 Setup & Execution Instructions

### Prerequisites
- Python 3.10+ (Tested on Python 3.13)
- Pip

### 1. Install Dependencies
```bash
pip install django pillow
```

### 2. Apply Database Migrations
```bash
python manage.py migrate
```

### 3. Populate Sample Luxury Fleet (Optional / Pre-configured)
The project comes pre-seeded with 12 prestige motorcars, high-resolution photographs, sample test drive bookings, and customer enquiries. If you wish to re-seed:
```bash
python manage.py seed_dealership
```

### 4. Run the Development Server
```bash
python manage.py runserver
```
Visit the application in your browser:
- **Public Showroom:** [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
- **Staff Operations Dashboard:** [http://127.0.0.1:8000/staff/login/](http://127.0.0.1:8000/staff/login/)
- **Django Advanced Admin:** [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)

---

## 🧪 Testing Suite

A suite of **26 Unit and Functional Tests** covers all core specifications, boundary conditions, and user stories.

Run the test suite with verbose output:
```bash
python manage.py test -v 2
```

### Test Coverage Highlights:
- **Unit Tests:** `Make`, `Car`, `TestDriveBooking`, and `Enquiry` model methods, string representations, finance estimation math, and form validators (e.g. past-date rejection, driving licence requirement).
- **CAPTCHA Validation Tests:** Image generation, session hash storage, valid submission acceptance, and rejection of invalid solutions.
- **Functional Tests:** Homepage loading, car filtering (single & combined), price sorting (asc/desc), detail views, 404 handling, test drive booking flow, enquiry dispatch, unauthenticated staff redirection, staff login, vehicle creation, sold toggle, and vehicle deletion.

---

## 📁 Directory Structure
```
d:/Gihans project-car deal/
├── config/                  # Django project configuration
│   ├── settings.py          # App settings, media/static paths, email backend
│   ├── urls.py              # Root routing & admin branding
│   └── wsgi.py              # WSGI entry point
├── dealership/              # Primary application package
│   ├── admin.py             # Custom Django admin models & actions
│   ├── captcha_utils.py     # Base64 PIL visual CAPTCHA engine
│   ├── forms.py             # EnquiryForm, TestDriveBookingForm, CarForm
│   ├── models.py            # Make, Car, TestDriveBooking, Enquiry
│   ├── tests.py             # 26 Unit and Functional tests
│   ├── urls.py              # Application routing
│   ├── views.py             # Public & Staff view logic
│   └── management/commands/ # seed_dealership command
├── media/cars/              # High-resolution car imagery
├── static/
│   ├── css/styles.css       # Bespoke luxury British Racing Green & Gold theme
│   └── js/main.js           # AJAX captcha refresh & interactive finance calculator
├── templates/dealership/    # Jinja/Django HTML templates
│   ├── base.html            # Core layout with sticky navbar & footer
│   ├── home.html            # Landing page with hero & quick search
│   ├── car_list.html        # Multi-filter inventory browsing & sorting
│   ├── car_detail.html      # Specs matrix & interactive finance estimator
│   ├── test_drive_booking.html # Test drive booking form
│   ├── test_drive_success.html # Appointment voucher confirmation
│   ├── enquiry.html         # Contact page with visual CAPTCHA
│   ├── enquiry_success.html # Enquiry confirmation
│   ├── staff_login.html     # Secure staff sign-in
│   ├── staff_dashboard.html # Restricted inventory management portal
│   ├── car_form.html        # Add / Edit vehicle in stock
│   └── car_confirm_delete.html # Remove car confirmation
├── sent_emails/             # Dispatched notification log files
├── db.sqlite3               # SQLite database with pre-seeded fleet
└── manage.py                # Django CLI tool
```

