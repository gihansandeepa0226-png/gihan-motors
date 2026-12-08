# Gihan Motors - Prestige & Luxury Dealership Platform
**Web Programming Coursework - Scenario 1: Car Dealership**  
**Showroom Address:** No: 215 E, Kandalanda, Homagama  
**Contact Telephone:** 078 135 6017  

A full-stack, responsive, and secure automotive dealership web application built using the **Django Framework** and **PostgreSQL**, crafted with a distinctive British Racing Green (`#0B2B20`) and Liquid Champagne Gold (`#C59B3F`) heritage luxury automotive aesthetic.

---

## 🌟 Key Features & Requirements Matrix

### 1. Basic Functionality
- **Home & Navigation:** Refined responsive layout with navigation header, luxury hero banner, quick search widget, brand makes showcase, featured vehicle cards, and trust pillars.
- **Browse Inventory:** Comprehensive vehicle gallery with high-resolution imagery, technical specs, price tags, and monthly finance estimates (`/cars/`).
- **Browse by Make:** Filter vehicles by manufacturer with live inventory counts.
- **Price Range Filter:** Filter stock by minimum and maximum budget ranges.
- **General & Specific Enquiries:** Contact form (`/enquiry/`) with a session-validated, one-time visual CAPTCHA, automated email dispatch, and database logging.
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

## Admin Account Setup

The project does not ship with a default administrator password. For a fresh database, create an administrator interactively:

```powershell
python manage.py createsuperuser
```

For production deployment, set `DJANGO_SECRET_KEY` to a unique secret in the hosting environment. The built-in fallback is only for local coursework demonstrations.

---

## 🚀 Setup & Execution Instructions

### Prerequisites
- Python 3.13
- Pip
- PostgreSQL server

### 1. Create a PostgreSQL database
Create a database and login role using pgAdmin or `psql`. For example:

```sql
CREATE ROLE gihan_motors_user WITH LOGIN PASSWORD 'choose-a-strong-password';
CREATE DATABASE gihan_motors OWNER gihan_motors_user;
```

Set the connection settings in PowerShell (replace the example password):

```powershell
$env:DB_NAME = "gihan_motors"
$env:DB_USER = "gihan_motors_user"
$env:DB_PASSWORD = "choose-a-strong-password"
$env:DB_HOST = "localhost"
$env:DB_PORT = "5432"
```

The app reads `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `DB_PORT`. Defaults are `gihan_motors`, `postgres`, an empty password, `localhost`, and `5432`; set credentials for your PostgreSQL installation rather than committing them.

### 2. Create and activate a virtual environment
Run these commands in PowerShell from the project folder:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` and activate again.

### 3. Install Dependencies
```bash
python -m pip install -r requirements.txt
```

### 4. Apply Database Migrations
```bash
python manage.py migrate
```

The ZIP made by `create_zip.py` excludes `.venv`, `.env`, and the old `db.sqlite3` file. It includes `sqlite-data.json`, a portable Django data fixture, so the PostgreSQL database on the presentation laptop can be populated from it. The fixture's filename does not mean the app uses SQLite.

For the presentation ZIP only, load the included sample data after migrations:

```bash
python manage.py loaddata sqlite-data.json
```

If the fixture is not available and you only need generated sample data, run:

```bash
python manage.py seed_dealership
```

For a fresh database without imported users, create an admin account with `python manage.py createsuperuser`. If you imported a fixture that already has users, use `python manage.py changepassword <username>` to set a new password.

### 5. Run the Development Server
```bash
python manage.py runserver
```
Visit the application in your browser:
- **Public Showroom:** [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
- **Staff Operations Dashboard:** [http://127.0.0.1:8000/staff/login/](http://127.0.0.1:8000/staff/login/)
- **Django Advanced Admin:** [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)

### Preparing a presentation ZIP
From the project folder, run:

```powershell
python create_zip.py
```

Copy `Gihan_Motors_Project_Submission.zip` to the other laptop, extract it, install Python 3.13 and PostgreSQL, then follow the database, virtual-environment, dependency, migration, and data-loading steps above. Set the `DB_*` environment variables in the same PowerShell window before running migrations, loading the fixture, and starting the server.

### Moving existing SQLite data
Changing the database setting does not copy records from `db.sqlite3`. Use the included `config/sqlite_export_settings.py` settings module to export the records:

```bash
python manage.py dumpdata --settings=config.sqlite_export_settings --natural-primary --natural-foreign --exclude contenttypes --exclude auth.permission --output sqlite-data.json
```

Then use the normal PostgreSQL settings to apply migrations and import the fixture:

```bash
python manage.py migrate
python manage.py loaddata sqlite-data.json
```

Keep a backup of `db.sqlite3` and the export until the PostgreSQL data has been verified. Uploaded car photos remain in `media/` and are not included in the database fixture. Delete the exported fixture when it is no longer needed.

---

## 🧪 Testing Suite

A suite of **28 Unit and Functional Tests** covers all core specifications, boundary conditions, and user stories.

Run the test suite with verbose output:
```bash
python manage.py test -v 2
```

### Test Coverage Highlights:
- **Unit Tests:** `Make`, `Car`, `TestDriveBooking`, and `Enquiry` model methods, string representations, finance estimation math, and form validators (e.g. past-date rejection, driving licence requirement).
- **CAPTCHA Validation Tests:** Image generation, keyed session-answer verification, one-time challenge use, valid submission acceptance, and rejection of invalid solutions without sending email.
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
│   ├── tests.py             # 28 Unit and Functional tests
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
├── db.sqlite3               # Existing SQLite data; not used by the app after PostgreSQL setup
└── manage.py                # Django CLI tool
```

