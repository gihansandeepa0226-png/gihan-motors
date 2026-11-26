import os
import urllib.request
from decimal import Decimal
from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.core.files import File
from dealership.models import Make, Car, TestDriveBooking, Enquiry


class Command(BaseCommand):
    help = "Seeds initial database with makes, vehicles, realistic photos, users, and test drives."

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE("Initializing Gihan Motors database seed..."))

        # 1. Create Superuser & Staff User
        if not User.objects.filter(username='admin').exists():
            admin_user = User.objects.create_superuser(
                username='admin',
                email='admin@gihanmotors.lk',
                password='AdminPassword2026!'
            )
            admin_user.first_name = 'Gihan'
            admin_user.last_name = 'Director'
            admin_user.save()
            self.stdout.write(self.style.SUCCESS("Created Superuser: admin / AdminPassword2026!"))
        else:
            admin_user = User.objects.get(username='admin')
            admin_user.set_password('AdminPassword2026!')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS("Updated Superuser: admin / AdminPassword2026!"))

        if not User.objects.filter(username='sales_manager').exists():
            sales_user = User.objects.create_user(
                username='sales_manager',
                email='sales@gihanmotors.lk',
                password='ManagerPass2026!'
            )
            sales_user.is_staff = True
            sales_user.first_name = 'James'
            sales_user.last_name = 'Kensington'
            sales_user.save()
            self.stdout.write(self.style.SUCCESS("Created Staff User: sales_manager / ManagerPass2026!"))

        # 2. Seed Makes
        makes_data = [
            {'name': 'Porsche', 'country_of_origin': 'Germany'},
            {'name': 'Mercedes-Benz', 'country_of_origin': 'Germany'},
            {'name': 'Aston Martin', 'country_of_origin': 'United Kingdom'},
            {'name': 'Land Rover', 'country_of_origin': 'United Kingdom'},
            {'name': 'BMW', 'country_of_origin': 'Germany'},
            {'name': 'Audi', 'country_of_origin': 'Germany'},
            {'name': 'Bentley', 'country_of_origin': 'United Kingdom'},
            {'name': 'Tesla', 'country_of_origin': 'United States'},
        ]

        makes_dict = {}
        for md in makes_data:
            make, created = Make.objects.get_or_create(
                name=md['name'],
                defaults={'country_of_origin': md['country_of_origin']}
            )
            makes_dict[md['name']] = make

        self.stdout.write(self.style.SUCCESS(f"Seeded {len(makes_dict)} Marques / Makes."))

        # 3. Seed Cars with Images
        # High quality royalty-free automotive Unsplash URLs
        cars_data = [
            {
                'make': 'Porsche',
                'model': '911 Carrera S (992)',
                'year': 2024,
                'price': Decimal('52,500,000.00'),
                'mileage': 4200,
                'body_type': 'Coupe',
                'transmission': 'Automatic',
                'fuel_type': 'Petrol',
                'engine': '3.0L Twin-Turbo Flat-Six',
                'power_bhp': 450,
                'exterior_color': 'Chalk White',
                'interior_color': 'Black / Bordeaux Red Leather',
                'doors': 2,
                'seats': 4,
                'vin': 'WP0AB2A97RS198421',
                'description': 'A stunning example of the iconic 992-generation 911 Carrera S finished in special order Chalk White. Equipped with the desirable 8-speed PDK dual-clutch transmission, Sport Chrono package, and Porsche Sports Exhaust. Maintained meticulously under Porsche official service history.',
                'key_features': 'Sport Chrono Package, Sport Exhaust System in Black, 20/21 Carrera Classic Wheels, BOSE Surround Sound, LED Matrix Headlights PDLS+, 18-Way Adaptive Sports Seats Plus',
                'image_url': 'https://images.unsplash.com/photo-1503376780353-7e6692767b70?w=1000&q=80',
                'is_featured': True,
                'is_sold': False,
            },
            {
                'make': 'Aston Martin',
                'model': 'DB12 V8 Super Tourer',
                'year': 2024,
                'price': Decimal('83,700,000.00'),
                'mileage': 1850,
                'body_type': 'Coupe',
                'transmission': 'Automatic',
                'fuel_type': 'Petrol',
                'engine': '4.0L Twin-Turbo AMG V8',
                'power_bhp': 671,
                'exterior_color': 'Aston Martin Racing Green',
                'interior_color': 'Oxford Tan Semi-Aniline Leather',
                'doors': 2,
                'seats': 4,
                'vin': 'SCFRKFB27PG002941',
                'description': 'The world-first Super Tourer. Finished in heritage Aston Martin Racing Green with an exquisite bespoke tan interior. Boasting 671 bhp and a handcrafted cabin featuring the brand new proprietary touch touchscreen infotainment architecture. Under manufacturer warranty until 2027.',
                'key_features': 'Bowers & Wilkins 1170W Spatial Audio, Carbon Ceramic Brakes with Bronze Calipers, 21-Inch Forged Satin Bronze Wheels, Ventilated Massage Comfort Seats, 360 Surround View System',
                'image_url': 'https://images.unsplash.com/photo-1618843479313-40f8afb4b4d8?w=1000&q=80',
                'is_featured': True,
                'is_sold': False,
            },
            {
                'make': 'Land Rover',
                'model': 'Range Rover SV P530 V8',
                'year': 2023,
                'price': Decimal('64,800,000.00'),
                'mileage': 8900,
                'body_type': 'SUV',
                'transmission': 'Automatic',
                'fuel_type': 'Petrol',
                'engine': '4.4L Twin-Turbocharged V8',
                'power_bhp': 523,
                'exterior_color': 'Santorini Black Metallic',
                'interior_color': 'Perlino Semi-Aniline Leather',
                'doors': 5,
                'seats': 5,
                'vin': 'SALWR2V47PA109382',
                'description': 'The pinnacle of luxury SUV motoring. Special Vehicle Operations (SV) bespoke Range Rover featuring exquisite ceramic controls and executive class rear seating. Capable of supreme cross-continental touring and whisper-quiet city refinement.',
                'key_features': 'SV Signature Suite 4-Seat Luxury Configuration, Meridian Signature Sound 1600W, Active Noise Cancellation, All-Wheel Steering, Electronic Air Suspension with Dynamic Response Pro',
                'image_url': 'https://images.unsplash.com/photo-1541348263662-e0c8de4259ba?w=1000&q=80',
                'is_featured': True,
                'is_sold': False,
            },
            {
                'make': 'Mercedes-Benz',
                'model': 'S580 4MATIC Long Wheelbase',
                'year': 2023,
                'price': Decimal('43,500,000.00'),
                'mileage': 11300,
                'body_type': 'Sedan',
                'transmission': 'Automatic',
                'fuel_type': 'Hybrid',
                'engine': '4.0L Bi-Turbo V8 with EQ Boost Mild Hybrid',
                'power_bhp': 496,
                'exterior_color': 'Obsidian Black Metallic',
                'interior_color': 'Sienna Brown Exclusive Nappa Leather',
                'doors': 4,
                'seats': 5,
                'vin': 'W1K2231761A083726',
                'description': 'Flagship executive saloon presenting an unrivalled whisper-quiet driving experience. Fitted with MBUX Augmented Reality Head-Up Display, 3D Driver Display, and Burmester High-End 4D Surround Sound.',
                'key_features': 'Burmester 4D High-End Sound System, MBUX Rear Seat Entertainment, Digital Light with Projection Function, Rear-Axle Steering (10-Degree), Executive Rear Chauffeur Package',
                'image_url': 'https://images.unsplash.com/photo-1617788138017-80ad40651399?w=1000&q=80',
                'is_featured': True,
                'is_sold': False,
            },
            {
                'make': 'BMW',
                'model': 'M4 Competition M xDrive',
                'year': 2024,
                'price': Decimal('37,200,000.00'),
                'mileage': 6100,
                'body_type': 'Coupe',
                'transmission': 'Automatic',
                'fuel_type': 'Petrol',
                'engine': '3.0L S58 Twin-Turbo Straight-Six',
                'power_bhp': 503,
                'exterior_color': 'Isle of Man Green',
                'interior_color': 'Kyalami Orange / Black Extended Merino Leather',
                'doors': 2,
                'seats': 4,
                'vin': 'WBA33AY05NCK19284',
                'description': 'An adrenaline-fueled driver coupe specified in iconic Isle of Man Green. The intelligent M xDrive system delivers lightning acceleration from 0-62 mph in just 3.5 seconds with rear-wheel drive mode on demand.',
                'key_features': 'M Carbon Exterior Package, M Carbon Bucket Seats, BMW Laserlight, M Head-Up Display, Harman Kardon Surround, M Drive Professional with Drift Analyser',
                'image_url': 'https://images.unsplash.com/photo-1580273916550-e323be2ae537?w=1000&q=80',
                'is_featured': False,
                'is_sold': False,
            },
            {
                'make': 'Audi',
                'model': 'RS6 Avant Carbon Black',
                'year': 2023,
                'price': Decimal('40,500,000.00'),
                'mileage': 14200,
                'body_type': 'Estate',
                'transmission': 'Automatic',
                'fuel_type': 'Petrol',
                'engine': '4.0L Twin-Turbocharged TFSI V8',
                'power_bhp': 591,
                'exterior_color': 'Nardo Grey',
                'interior_color': 'Valcona Leather with Honeycomb Stitching',
                'doors': 5,
                'seats': 5,
                'vin': 'WAUZZZF27NA019284',
                'description': 'The definitive performance estate car. Blending supercar pace with family wagon versatility. Finished in celebrated Nardo Grey with gloss carbon exterior trim pack and dynamic quattro all-wheel-drive.',
                'key_features': 'RS Sports Exhaust System, 22-Inch 5-V-Spoke Gloss Black Alloys, Bang & Olufsen Premium 3D Sound, Panoramic Glass Sunroof, HD Matrix LED with Audi Laser Light',
                'image_url': 'https://images.unsplash.com/photo-1603584173870-7f23fdae1b7a?w=1000&q=80',
                'is_featured': False,
                'is_sold': False,
            },
            {
                'make': 'Porsche',
                'model': 'Taycan 4S Cross Turismo',
                'year': 2024,
                'price': Decimal('38,700,000.00'),
                'mileage': 5400,
                'body_type': 'Estate',
                'transmission': 'Automatic',
                'fuel_type': 'Electric',
                'engine': 'Dual Permanent Magnet Synchronous Motors (93.4 kWh)',
                'power_bhp': 563,
                'exterior_color': 'Gentian Blue Metallic',
                'interior_color': 'Two-Tone Black / Crayon Smooth Leather',
                'doors': 5,
                'seats': 5,
                'vin': 'WP0AA2Y14PSA88291',
                'description': 'Zero emissions with pure Porsche soul. The Cross Turismo variant provides gravel road ride height flexibility alongside electrifying launch control acceleration. Up to 280 miles WLTP range with 270 kW ultra-fast charging.',
                'key_features': 'Off-road Design Package, Performance Battery Plus (93.4 kWh), Passenger Display Screen, 21-Inch Cross Turismo Design Wheels, Panoramic Fixed Glass Roof, Adaptive Air Suspension',
                'image_url': 'https://images.unsplash.com/photo-1614162692292-7ac56d7f7f1e?w=1000&q=80',
                'is_featured': False,
                'is_sold': False,
            },
            {
                'make': 'Bentley',
                'model': 'Continental GT V8 Mulliner',
                'year': 2022,
                'price': Decimal('70,500,000.00'),
                'mileage': 12100,
                'body_type': 'Coupe',
                'transmission': 'Automatic',
                'fuel_type': 'Petrol',
                'engine': '4.0L Twin-Turbocharged V8',
                'power_bhp': 542,
                'exterior_color': 'Damson Purple Metallic',
                'interior_color': 'Linen and Imperial Blue Hide',
                'doors': 2,
                'seats': 4,
                'vin': 'SCBCF4ZG3NC089312',
                'description': 'Handcrafted in Crewe, England. Featuring the celebrated Bentley Rotating Display, diamond-in-diamond quilting, and sports exhaust. An absolute masterclass in British craftsmanship.',
                'key_features': 'Bentley Rotating Display, Naim for Bentley 2200W Audio, Touring Specification (Night Vision & Head-Up), Front Seat Comfort Specification, 22-Inch Mulliner Driving Wheels',
                'image_url': 'https://images.unsplash.com/photo-1542282088-72c9c27ed0cd?w=1000&q=80',
                'is_featured': False,
                'is_sold': False,
            },
            {
                'make': 'Tesla',
                'model': 'Model S Plaid Tri-Motor',
                'year': 2023,
                'price': Decimal('37,000,000.00'),
                'mileage': 15400,
                'body_type': 'Sedan',
                'transmission': 'Automatic',
                'fuel_type': 'Electric',
                'engine': 'Tri-Motor All-Wheel Drive Platform',
                'power_bhp': 1020,
                'exterior_color': 'Pearl White Multi-Coat',
                'interior_color': 'All Black Premium Interior with Carbon Trim',
                'doors': 4,
                'seats': 5,
                'vin': '5YJSA1E63PF928172',
                'description': 'Mind-bending performance: 0-60 mph in 1.99 seconds. 1,020 horsepower through three independent carbon-sleeved motors with torque vectoring across the rear axle.',
                'key_features': 'Full Self-Driving Computer Capability, Yoke Steering, 22-Speaker 960W Audio with Active Noise Reduction, 17-Inch Cinematic Gaming Display, Carbon Rear Spoiler',
                'image_url': 'https://images.unsplash.com/photo-1560958089-b8a1929cea89?w=1000&q=80',
                'is_featured': False,
                'is_sold': False,
            },
            {
                'make': 'Land Rover',
                'model': 'Defender 110 V8 Carpathian Edition',
                'year': 2024,
                'price': Decimal('46,500,000.00'),
                'mileage': 7300,
                'body_type': 'SUV',
                'transmission': 'Automatic',
                'fuel_type': 'Petrol',
                'engine': '5.0L Supercharged V8',
                'power_bhp': 518,
                'exterior_color': 'Carpathian Grey with Satin Protective Film',
                'interior_color': 'Ebony Windsor Leather with Dinamica Suedecloth',
                'doors': 5,
                'seats': 5,
                'vin': 'SALWB2V44PA293810',
                'description': 'The ultimate expression of Defender ruggedness combined with supercharged V8 thunder. Factory Carpathian Edition with satin matte protective wrap and quad exhaust tailpipes.',
                'key_features': 'Carpathian Gloss Black Contrast Roof & Hood, 22-Inch Gloss Dark Grey Wheels with Xenon Blue Calipers, Meridian Surround Sound System, ClearSight Rear View Mirror, Electronic Active Differential',
                'image_url': 'https://images.unsplash.com/photo-1506015391300-4802dc74de2e?w=1000&q=80',
                'is_featured': False,
                'is_sold': False,
            },
            # MARKED AS SOLD (Demonstrating Sold badge, Sold filter, and Sold admin toggle)
            {
                'make': 'Mercedes-Benz',
                'model': 'G63 AMG Bi-Turbo Magno',
                'year': 2023,
                'price': Decimal('76,400,000.00'),
                'mileage': 9800,
                'body_type': 'SUV',
                'transmission': 'Automatic',
                'fuel_type': 'Petrol',
                'engine': '4.0L Bi-Turbo V8 Handcrafted AMG',
                'power_bhp': 577,
                'exterior_color': 'G Manufaktur Night Black Magno (Matte)',
                'interior_color': 'Bengal Red / Black Two-Tone Nappa Leather',
                'doors': 5,
                'seats': 5,
                'vin': 'W1N4632761X094821',
                'description': '[SOLD - EXAMPLE OF COMPLETED VEHICLE SALE] The definitive luxury off-road icon. Specified in stealth Night Black Magno with contrasting Bengal Red leather and carbon fibre trim.',
                'key_features': 'AMG Night Package II, 22-Inch Forged Cross-Spoke Matte Black Wheels, Burmester Surround Sound, AMG Performance Exhaust with Dual Side Pipes, Exclusive Line Plus Interior',
                'image_url': 'https://images.unsplash.com/photo-1520031441872-265e4ff70366?w=1000&q=80',
                'is_featured': False,
                'is_sold': True,  # MARKED AS SOLD
            },
            {
                'make': 'BMW',
                'model': 'M8 Competition Gran Coupe',
                'year': 2022,
                'price': Decimal('85,000,000.00'),
                'mileage': 18900,
                'body_type': 'Sedan',
                'transmission': 'Automatic',
                'fuel_type': 'Petrol',
                'engine': '4.4L Twin-Turbocharged V8',
                'power_bhp': 617,
                'exterior_color': 'Brands Hatch Grey',
                'interior_color': 'Midrand Beige / Alcantara Two-Tone',
                'doors': 4,
                'seats': 5,
                'vin': 'WBA33AY05NC882194',
                'description': '[SOLD - EXAMPLE OF COMPLETED VEHICLE SALE] Four-door luxury supercar capability. Powered by BMW M Motorsport 617 bhp twin-turbo V8 with bespoke switchable M xDrive.',
                'key_features': 'M Carbon Ceramic Brakes, Bowers & Wilkins Diamond Surround Sound System, Carbon Core Chassis, M Sport Exhaust System, Alcantara Headliner',
                'image_url': 'https://images.unsplash.com/photo-1555215695-3004980ad54e?w=1000&q=80',
                'is_featured': False,
                'is_sold': True,  # MARKED AS SOLD
            },
        ]

        # Directory for media files
        media_cars_dir = os.path.join('media', 'cars')
        os.makedirs(media_cars_dir, exist_ok=True)

        for i, cdata in enumerate(cars_data, start=1):
            make_obj = makes_dict[cdata['make']]

            # Check if car exists
            car, created = Car.objects.get_or_create(
                vin=cdata['vin'],
                defaults={
                    'make': make_obj,
                    'model': cdata['model'],
                    'year': cdata['year'],
                    'price': cdata['price'],
                    'mileage': cdata['mileage'],
                    'body_type': cdata['body_type'],
                    'transmission': cdata['transmission'],
                    'fuel_type': cdata['fuel_type'],
                    'engine': cdata['engine'],
                    'power_bhp': cdata['power_bhp'],
                    'exterior_color': cdata['exterior_color'],
                    'interior_color': cdata['interior_color'],
                    'doors': cdata['doors'],
                    'seats': cdata['seats'],
                    'description': cdata['description'],
                    'key_features': cdata['key_features'],
                    'is_featured': cdata['is_featured'],
                    'is_sold': cdata['is_sold'],
                }
            )

            # Download or attach image if needed
            image_filename = f"car_{car.pk}_{car.make.slug}_{i}.jpg"
            target_path = os.path.join(media_cars_dir, image_filename)

            if not car.image or not os.path.exists(car.image.path):
                if not os.path.exists(target_path):
                    try:
                        self.stdout.write(f"Downloading photograph for {car.display_title}...")
                        req = urllib.request.Request(
                            cdata['image_url'],
                            headers={'User-Agent': 'Mozilla/5.0'}
                        )
                        with urllib.request.urlopen(req, timeout=10) as resp, open(target_path, 'wb') as f:
                            f.write(resp.read())
                    except Exception as e:
                        self.stdout.write(self.style.WARNING(f"Image download failed for {car.display_title}: {e}. Generating placeholder."))
                        from PIL import Image, ImageDraw
                        img = Image.new('RGB', (1000, 600), color=(15, 43, 32))
                        d = ImageDraw.Draw(img)
                        d.text((100, 260), f"{car.year} {car.display_title}", fill=(212, 175, 55))
                        img.save(target_path)

                with open(target_path, 'rb') as f:
                    car.image.save(image_filename, File(f), save=True)

            self.stdout.write(self.style.SUCCESS(f"Processed: {car.year} {car.display_title} (Rs.{car.price:,.2f}) - Sold: {car.is_sold}"))

        # 4. Seed sample Test Drive Bookings
        porsche = Car.objects.filter(make__name='Porsche', is_sold=False).first()
        aston = Car.objects.filter(make__name='Aston Martin', is_sold=False).first()

        if porsche and not TestDriveBooking.objects.filter(email='lord.charleston@mayfair.co.uk').exists():
            TestDriveBooking.objects.create(
                car=porsche,
                full_name='Lord Edward Charleston',
                email='lord.charleston@mayfair.co.uk',
                phone='+44 7700 900451',
                booking_date=date.today() + timedelta(days=2),
                time_slot='11:00 AM',
                has_valid_license=True,
                special_requests='Interested in evaluating dual-clutch transmission on the A40 route.',
                status='Confirmed'
            )

        if aston and not TestDriveBooking.objects.filter(email='victoria.sterling@knightsbridge.com').exists():
            TestDriveBooking.objects.create(
                car=aston,
                full_name='Lady Victoria Sterling',
                email='victoria.sterling@knightsbridge.com',
                phone='+44 7700 900882',
                booking_date=date.today() + timedelta(days=4),
                time_slot='03:30 PM',
                has_valid_license=True,
                special_requests='Please have the Bowers & Wilkins audio demonstration track pre-loaded.',
                status='Pending'
            )

        # 5. Seed sample Customer Enquiries
        if porsche and not Enquiry.objects.filter(email='dr.henry.graham@harleystreet.co.uk').exists():
            Enquiry.objects.create(
                car=porsche,
                name='Dr. Henry Graham',
                email='dr.henry.graham@harleystreet.co.uk',
                phone='+44 7700 900319',
                subject='Financing Terms & Part-Exchange for 2021 Taycan',
                enquiry_type='Pricing & Finance',
                message='Good afternoon. I am currently driving a 2021 Taycan 4S with 18k miles. Could you kindly prepare a formal part-exchange valuation and monthly repayment proposal over 48 months for the 992 Carrera S in Chalk White? Many thanks.',
                status='New'
            )

        if not Enquiry.objects.filter(email='marcus.vance@vanceholdings.co.uk').exists():
            Enquiry.objects.create(
                car=None,
                name='Marcus Vance Esq.',
                email='marcus.vance@vanceholdings.co.uk',
                phone='+44 7700 900722',
                subject='Bespoke Acquisition Request: Ferrari Roma Spider',
                enquiry_type='General',
                message='Dear Veridian Acquisitions, I am seeking a low-mileage Ferrari Roma Spider in Grigio Silverstone or Blu Tour de France for immediate summer collection. Please notify me if one enters your inventory.',
                status='In Progress'
            )

        self.stdout.write(self.style.SUCCESS("Database seeding completed successfully!"))
