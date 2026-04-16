from django.db import models
from django.conf import settings  # Add this import
from django.shortcuts import render
from django.utils import timezone
from core.models import User  # Import the custom User models

class ParkingArea(models.Model):
    # Change 'User' to 'settings.AUTH_USER_MODEL'
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='parking_areas'
    )
    name = models.CharField(max_length=100)
    address = models.TextField()
    city = models.CharField(max_length=50)
    total_slots = models.IntegerField(default=0)
    
    def __str__(self):
        return self.name

class ParkingSlot(models.Model):
    SLOT_TYPES = [('Premium', 'Premium'), ('General', 'General')]
    area = models.ForeignKey(ParkingArea, on_delete=models.CASCADE, related_name='slots')
    slot_number = models.CharField(max_length=10)
    slot_type = models.CharField(max_length=20, choices=SLOT_TYPES, default='General')
    price_per_hour = models.DecimalField(max_digits=10, decimal_places=2)
    is_available = models.BooleanField(default=True)
    def is_currently_occupied(self):
        now = timezone.now()
        # Checks if any 'Pending' or 'Completed' booking exists for THIS slot RIGHT NOW
        return self.booking_set.filter(
            start_time__lte=now,
            end_time__gte=now,
            status__in=['Pending', 'Completed']
        ).exists()
    # ADD THIS LINE:
    features = models.CharField(max_length=255, blank=True, null=True, help_text="e.g. EV Charging, CCTV")

    def is_currently_occupied(self):
        now = timezone.now()
        # Check if any booking for this slot covers 'now'
        return self.booking_set.filter(
            start_time__lte=now,
            end_time__gte=now,
            status__in=['Pending', 'Completed']
        ).exists()

    def __str__(self):
        return f"{self.area.name} - {self.slot_number}"
    


class Vehicle(models.Model):
    VEHICLE_TYPES = [
        ('2-Wheeler', '2-Wheeler'),
        ('4-Wheeler', '4-Wheeler'),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    # Remove 'placeholder' from here:
    vehicle_name = models.CharField(max_length=50,null=True, blank=True) 
    vehicle_number = models.CharField(max_length=20, unique=True,null=True, blank=True)
    vehicle_type = models.CharField(max_length=20, choices=VEHICLE_TYPES,null=True, blank=True)

    def __str__(self):
        return f"{self.vehicle_name} ({self.vehicle_number})"
    

class Booking(models.Model):
    STATUS_CHOICES = [('Pending', 'Pending'), ('Completed', 'Completed'), ('Cancelled', 'Cancelled')]
    
    # Change 'User' to 'settings.AUTH_USER_MODEL'
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    slot = models.ForeignKey(ParkingSlot, on_delete=models.CASCADE)
    vehicle = models.ForeignKey(Vehicle, on_delete=models.SET_NULL, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    start_time = models.DateTimeField(default=timezone.now)
    end_time = models.DateTimeField()
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        #db_table = 'booking'  # Optional: specify custom table name 



