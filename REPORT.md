# Gihan Motors: Web Development Coursework Report
**Module:** Web Programming | **Scenario 1:** Car Dealership  
**Dealership Address:** No: 215 E, Kandalanda, Homagama  
**Contact:** 078 135 6017 | **Framework:** Django (Python 3.13) & PostgreSQL  

---

### 1. Site Structure
The application adopts Django’s Model-View-Template (MVT) architectural pattern, separating data models, view controllers, and presentation layers. 

- **Public Client Interface:**
  - `home` (`/`): Landing page featuring curated hero banners, multi-parameter quick search, brand pills, featured vehicles, and dealership trust pillars.
  - `car_list` (`/cars/`): Responsive showroom catalog supporting combined filtering (make, budget, body style, powertrain, transmission, status) and dynamic price/mileage sorting.
  - `car_detail` (`/cars/<id>/`): Comprehensive engineering specification matrix, interactive client finance calculator (dynamic deposit/term adjustments), and similar vehicle suggestions.
  - `test_drive` (`/test-drive/`): Road trial booking module enforcing date validation and issuing unique voucher references (`TD-XXXXXXXX`).
  - `enquiry` (`/enquiry/`): Customer correspondence form backed by a custom visual CAPTCHA engine and email logging.
- **Restricted Staff Administration:**
  - `staff_dashboard` (`/staff/dashboard/`): Operational panel with stock analytics, one-click vehicle sold toggling, inventory deletion, test drive appointment confirmation, and enquiry management.
  - `car_create` & `car_edit` (`/staff/cars/add/`): Vehicle inventory authoring with multipart image uploads.
  - Standard Django Administration (`/admin/`): Database management with batch actions and image previews.

### 2. Instructions & Admin Account Setup
To launch the platform locally:
1. Create a PostgreSQL database and login role, then set the `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `DB_PORT` environment variables.
2. Install dependencies: `pip install -r requirements.txt`.
3. Apply migrations: `python manage.py migrate`.
4. Create an administrator account when needed: `python manage.py createsuperuser`.
5. Launch development server: `python manage.py runserver`.
6. Open `http://127.0.0.1:8000/` in any modern browser.

Administrators can sign in via the top bar "Staff Login" link or navigate directly to `/staff/login/`. No default administrator credentials are included in the repository.

### 3. Testing Strategy
A systematic test suite consisting of 28 automated Unit and Functional tests was engineered using Django’s test framework (`django.test.TestCase` and `Client`):
- **Unit Testing:** Evaluates model validation, slugification, methods (`monthly_finance_estimate`, `is_available`), and form cleaning logic (rejection of past test-drive dates and unconfirmed driving licenses).
- **CAPTCHA & Security Testing:** Validates keyed session-answer verification, generation of base64 PNG challenge data, one-time challenge use, acceptance of valid solutions, and rejection of invalid submissions without email dispatch.
- **Functional & Integration Testing:** Verifies HTTP response codes (200, 302, 404), URL reversing, complex multi-filter database queries, ascending/descending price sorting, public inquiry email logging, and role-based access controls ensuring unauthorized visitors cannot access staff endpoints.

### 4. Security Considerations
- **Authentication & RBAC:** Enforces Django’s PBKDF2 with SHA-256 password hashing. Staff views are secured with `@user_passes_test` and session authentication. Administrative passwords are never leaked in client-facing footers.
- **Cross-Site Request Forgery (CSRF):** Every POST form incorporates token verification (`{% csrf_token %}`).
- **Spam Mitigation:** Custom offline Pillow-rendered CAPTCHA stores keyed HMAC-SHA-256 answer digests in server-side sessions and consumes each challenge after one submission attempt. This helps deter basic automated spam without an external CAPTCHA service.
- **Injection Protection:** Django Object-Relational Mapping (ORM) utilizes parameterized queries, neutralizing SQL injection vectors. All template outputs are automatically HTML-escaped to defend against Cross-Site Scripting (XSS).

### 5. Critical Evaluation
The implemented system successfully fulfills all primary and extended specifications of Scenario 1. The visual identity diverges from stereotypical dark/neon themes, adopting an opulent British Racing Green and Champagne Gold palette. Strengths include the offline, self-contained CAPTCHA, real-time client-side finance modeling, and two-way notification emails. Future iterations could integrate payment gateways for online reservation deposits and SMS booking confirmations via Twilio.

---

### References
- Django Software Foundation (2024) *Django Documentation (Version 6)*. Available at: https://docs.djangoproject.com/ (Accessed: 14 November 2026).
- Mozilla Developer Network (2024) *Website Security - Django Web Framework*. MDN Web Docs. Available at: https://developer.mozilla.org/ (Accessed: 14 November 2026).
- Python Imaging Library (2024) *Pillow Documentation*. Available at: https://pillow.readthedocs.io/ (Accessed: 14 November 2026).
- W3C (2023) *Web Content Accessibility Guidelines (WCAG) 2.2*. World Wide Web Consortium. Available at: https://www.w3.org/TR/WCAG22/ (Accessed: 14 November 2026).

