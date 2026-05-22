import os
import sys
import django
from django.utils import timezone
from datetime import timedelta
import random

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from accounts.models import CustomUser
from lost_and_found.models import Ride, RideRequest

def seed_rides():
    # Get users
    users = {u.username: u for u in CustomUser.objects.all()}
    
    if not users:
        print("No users found. Please create users first.")
        return

    # Helper to get user or first available
    def get_user(uname):
        return users.get(uname, list(users.values())[0])

    # Clear existing rides for a clean demo if desired, 
    # but here we'll just add to show variety.
    # Ride.objects.all().delete() 

    now = timezone.now()

    print("Seeding diverse ride scenarios...")

    # 1. OPEN RIDE: Byron to Central Plaza
    r1 = Ride.objects.create(
        driver=get_user('Byron'),
        pickup_location="Main Library",
        drop_location="Central Plaza",
        departure_time=now + timedelta(hours=5),
        seats_available=3,
        status='open',
        contact_number="9876543210",
        pickup_lat=17.3850, pickup_lng=78.4867,
        drop_lat=17.3855, drop_lng=78.4860
    )
    print(f"Created Open Ride: {r1}")

    # 2. FULL RIDE: aafreen to Sports Complex
    r2 = Ride.objects.create(
        driver=get_user('aafreen'),
        pickup_location="Bus Stand",
        drop_location="Sports Complex",
        departure_time=now + timedelta(hours=2),
        seats_available=0,
        status='full',
        contact_number="9123456789",
        pickup_lat=17.3890, pickup_lng=78.4907,
        drop_lat=17.3820, drop_lng=78.4837
    )
    # Add approved passenger
    RideRequest.objects.create(
        passenger=get_user('teststudent'),
        ride=r2,
        seats_requested=1,
        status='approved'
    )
    print(f"Created Full Ride (with approved passenger): {r2}")

    # 3. COMPLETED RIDE: aaf to Block A
    r3 = Ride.objects.create(
        driver=get_user('aaf'),
        pickup_location="Hostel Block D",
        drop_location="Block A - Seminar Hall",
        departure_time=now - timedelta(days=1),
        seats_available=2,
        status='completed',
        contact_number="8888888888",
        pickup_lat=17.3830, pickup_lng=78.4847,
        drop_lat=17.3860, drop_lng=78.4877
    )
    # Add an approved passenger who can now rate
    RideRequest.objects.create(
        passenger=get_user('aafreen'),
        ride=r3,
        seats_requested=1,
        status='approved'
    )
    print(f"Created Completed Ride (yesterday): {r3}")

    # 4. PENDING REQUEST SCENARIO: Byron from Main Gate
    r4 = Ride.objects.create(
        driver=get_user('Byron'),
        pickup_location="Main Gate",
        drop_location="Main Library",
        departure_time=now + timedelta(hours=10),
        seats_available=4,
        status='open',
        contact_number="9999988888",
        pickup_lat=17.3880, pickup_lng=78.4897,
        drop_lat=17.3850, drop_lng=78.4867
    )
    RideRequest.objects.create(
        passenger=get_user('teststudent'),
        ride=r4,
        seats_requested=2,
        status='pending'
    )
    print(f"Created Ride with Pending Request: {r4}")

    # 5. CANCELLED RIDE: aafreen to Railway Station
    r5 = Ride.objects.create(
        driver=get_user('aafreen'),
        pickup_location="Student Center",
        drop_location="Railway Station",
        departure_time=now + timedelta(hours=1),
        seats_available=2,
        status='cancelled',
        contact_number="7777777777",
        pickup_lat=17.3870, pickup_lng=78.4887,
        drop_lat=17.3810, drop_lng=78.4827
    )
    print(f"Created Cancelled Ride: {r5}")

    # 6. RECENTLY COMPLETED (For Rating test): teststudent to Innovation Lab
    r6 = Ride.objects.create(
        driver=get_user('teststudent'),
        pickup_location="Central Plaza",
        drop_location="Block C - Innovation Lab",
        departure_time=now - timedelta(hours=2),
        seats_available=1,
        status='completed',
        contact_number="6666666666",
        pickup_lat=17.3855, pickup_lng=78.4860,
        drop_lat=17.3840, drop_lng=78.4857
    )
    RideRequest.objects.create(
        passenger=get_user('Byron'),
        ride=r6,
        seats_requested=1,
        status='approved'
    )
    print(f"Created Recently Completed Ride (ready for rating): {r6}")

    print("\nAll demo scenarios seeded successfully!")

if __name__ == "__main__":
    seed_rides()
