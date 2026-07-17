"""
Seed data management command.
Creates initial specialties and hospitals for development.

Usage: python manage.py seed_data
"""

from django.core.management.base import BaseCommand

from apps.clinicians.models import Specialty, Hospital


SPECIALTIES = [
    ('General Medicine', 'Primary care and general health consultations.', '🩺'),
    ('Cardiology', 'Heart and cardiovascular system disorders.', '❤️'),
    ('Dermatology', 'Skin, hair, and nail conditions.', '🧴'),
    ('Orthopedics', 'Bones, joints, and musculoskeletal system.', '🦴'),
    ('Neurology', 'Brain, spinal cord, and nervous system.', '🧠'),
    ('Pediatrics', 'Medical care for infants, children, and adolescents.', '👶'),
    ('Psychiatry', 'Mental health and behavioral disorders.', '🧘'),
    ('Ophthalmology', 'Eye and vision care.', '👁️'),
    ('ENT (Otolaryngology)', 'Ear, nose, and throat conditions.', '👂'),
    ('Gastroenterology', 'Digestive system and gastrointestinal tract.', '🫁'),
    ('Pulmonology', 'Lung and respiratory system.', '🫁'),
    ('Endocrinology', 'Hormones and metabolic disorders.', '⚗️'),
    ('Urology', 'Urinary tract and male reproductive system.', '🏥'),
    ('Gynecology', 'Female reproductive system health.', '🏥'),
    ('Oncology', 'Cancer diagnosis and treatment.', '🎗️'),
    ('Dentistry', 'Oral and dental health.', '🦷'),
]

HOSPITALS = [
    ('City General Hospital', '123 Main Street', 'Mumbai', 'Maharashtra', '400001', '022-12345678'),
    ('Apollo Medical Center', '456 Park Road', 'Delhi', 'Delhi', '110001', '011-23456789'),
    ('Fortis Healthcare', '789 Health Avenue', 'Bangalore', 'Karnataka', '560001', '080-34567890'),
    ('AIIMS', 'Sri Aurobindo Marg', 'Delhi', 'Delhi', '110029', '011-26588500'),
    ('Manipal Hospital', '98 HAL Airport Road', 'Bangalore', 'Karnataka', '560017', '080-25024444'),
]


class Command(BaseCommand):
    help = 'Seed the database with initial specialties and hospitals.'

    def handle(self, *args, **options):
        self.stdout.write('Seeding specialties...')
        for name, desc, icon in SPECIALTIES:
            obj, created = Specialty.objects.get_or_create(
                name=name,
                defaults={'description': desc, 'icon': icon},
            )
            status = 'Created' if created else 'Exists'
            self.stdout.write(f'  {status}: {name}')

        self.stdout.write('\nSeeding hospitals...')
        for name, addr, city, state, pin, phone in HOSPITALS:
            obj, created = Hospital.objects.get_or_create(
                name=name,
                defaults={
                    'address': addr,
                    'city': city,
                    'state': state,
                    'pincode': pin,
                    'phone': phone,
                },
            )
            status = 'Created' if created else 'Exists'
            self.stdout.write(f'  {status}: {name}')

        self.stdout.write(self.style.SUCCESS('\nSeed data loaded successfully!'))
