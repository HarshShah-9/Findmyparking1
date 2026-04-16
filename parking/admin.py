from django.contrib import admin

# Register your models here.
# admin.py
from .models import ParkingArea, ParkingSlot, Booking
admin.site.register(ParkingArea)
admin.site.register(ParkingSlot)
admin.site.register(Booking)


