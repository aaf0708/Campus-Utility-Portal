from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import datetime
import random
import string

User = settings.AUTH_USER_MODEL


# =============================
# LOST & FOUND SYSTEM
# =============================

CATEGORY_CHOICES = [
    ('bag', 'Bag'),
    ('wallet', 'Wallet'),
    ('bottle', 'Bottle'),
    ('phone', 'Phone'),
    ('id_card', 'ID Card'),
    ('keys', 'Keys'),
    ('other', 'Other'),
]

ITEM_STATUS_CHOICES = [
    ('open', 'Open'),
    ('matched', 'Matched'),
    ('resolved', 'Resolved'),
]

CLAIM_STATUS_CHOICES = [
    ('pending', 'Pending'),
    ('approved', 'Approved'),
    ('rejected', 'Rejected'),
]

RISK_LEVEL_CHOICES = [
    ('low', 'Low'),
    ('medium', 'Medium'),
    ('high', 'High'),
]


class LostItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    title = models.CharField(max_length=200)
    description = models.TextField()

    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    location = models.CharField(max_length=200)

    lost_date = models.DateField()

    image = models.ImageField(upload_to='lost_items/', blank=True, null=True)

    hidden_identifier = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    status = models.CharField(
        max_length=20,
        choices=ITEM_STATUS_CHOICES,
        default='open'
    )

    color = models.CharField(max_length=50, blank=True)
    brand = models.CharField(max_length=100, blank=True)
    location_type = models.CharField(max_length=100, blank=True)
    time_slot = models.CharField(max_length=50, blank=True)
    unique_features = models.TextField(blank=True)

    image = models.ImageField(upload_to='items/', null=True, blank=True)

    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Lost - {self.title}"


class FoundItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    title = models.CharField(max_length=200)
    description = models.TextField()
    
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)

    location = models.CharField(max_length=200)

    found_date = models.DateField()
    hidden_identifier = models.CharField(max_length=100, blank=True, null=True)
    image = models.ImageField(upload_to='found_items/', blank=True, null=True)

    status = models.CharField(
        max_length=20,
        choices=ITEM_STATUS_CHOICES,
        default='open'
    )

    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Found - {self.title}"


class Claim(models.Model):
    claimant = models.ForeignKey(User, on_delete=models.CASCADE)

    found_item = models.ForeignKey(FoundItem, on_delete=models.CASCADE)

    proof_text = models.TextField()

    hidden_answer = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    fraud_score = models.IntegerField(default=0)

    risk_level = models.CharField(
        max_length=20,
        choices=RISK_LEVEL_CHOICES,
        default='low'
    )

    claim_status = models.CharField(
        max_length=20,
        choices=CLAIM_STATUS_CHOICES,
        default='pending'
    )

    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.claimant} claiming {self.found_item.title}"


# =============================
# BORROW LEND SYSTEM
# =============================

class LendItem(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="lend_items")
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    image = models.ImageField(upload_to="lend_items/", null=True, blank=True)

    def __str__(self):
        return f"{self.title} by {self.owner.username}"


class BorrowRequest(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    ]
    item = models.ForeignKey(LendItem, on_delete=models.CASCADE, related_name="borrow_requests", default=1)
    requester = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="borrow_requests",null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")
    requested_at = models.DateTimeField(default=timezone.now)
  
    def __str__(self):
        return f"{self.item.title} requested by {self.requester.username}"


from django.db import models
from django.conf import settings

class Event(models.Model):
    CATEGORY_CHOICES = [
        ('sports', 'Sports'),
        ('technical', 'Technical'),
        ('cultural', 'Cultural'),
        ('workshop', 'Workshop'),
        ('seminar', 'Seminar'),
        ('other', 'Other'),
    ]

    title = models.CharField(max_length=255)
    description = models.TextField()
    image = models.ImageField(upload_to='event_images/', blank=True, null=True)
    date = models.DateTimeField()
    location = models.CharField(max_length=255)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='other')
    
    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_events',
        default=1
    )

    attendees = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name='attending_events'
    )

    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.title


# =============================
# CERTIFICATE SYSTEM
# =============================

def generate_certificate_id():
    """Generate a short unique certificate ID like CERT-A3F7K2"""
    chars = string.ascii_uppercase + string.digits
    suffix = ''.join(random.choices(chars, k=6))
    return f"CERT-{suffix}"


class Certificate(models.Model):
    certificate_id = models.CharField(
        max_length=20,
        unique=True,
        editable=False,
        db_index=True
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='certificates'
    )
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='certificates'
    )
    issued_at = models.DateTimeField(default=timezone.now)
    organizer_name = models.CharField(
        max_length=255,
        blank=True,
        default='Campus Connect'
    )
    pdf_file = models.FileField(
        upload_to='certificates/',
        blank=True,
        null=True
    )
    qr_code = models.ImageField(
        upload_to='certificates/qr/',
        blank=True,
        null=True
    )
    authority_name = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )
    authority_signature = models.ImageField(
        upload_to='certificates/signatures/',
        blank=True,
        null=True
    )

    def save(self, *args, **kwargs):
        if not self.certificate_id:
            # Ensure uniqueness
            cid = generate_certificate_id()
            while Certificate.objects.filter(certificate_id=cid).exists():
                cid = generate_certificate_id()
            self.certificate_id = cid
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.certificate_id} — {self.user.username} @ {self.event.title}"


class Ride(models.Model):
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('full', 'Full'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    driver = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='rides_driven')
    pickup_location = models.CharField(max_length=255)
    drop_location = models.CharField(max_length=255)
    departure_time = models.DateTimeField()
    seats_available = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    contact_number = models.CharField(max_length=20)
    
    # Map Coordinates
    pickup_lat = models.FloatField(null=True, blank=True)
    pickup_lng = models.FloatField(null=True, blank=True)
    drop_lat = models.FloatField(null=True, blank=True)
    drop_lng = models.FloatField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.pickup_location} to {self.drop_location} by {self.driver.username}"


class RideRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled'),
    ]
    
    passenger = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='ride_requests')
    ride = models.ForeignKey(Ride, on_delete=models.CASCADE, related_name='requests')
    seats_requested = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Request by {self.passenger.username} for {self.ride}"

class RideReview(models.Model):
    ride = models.OneToOneField(Ride, on_delete=models.CASCADE, related_name='review')
    passenger = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews_given')
    driver = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews_received')
    rating = models.PositiveIntegerField(default=5) # 1-5
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Review for {self.driver.username} - {self.rating} stars"
