from django.shortcuts import render,redirect
from django.contrib.auth.decorators import login_required
from .decorators import role_required
from .forms import ParkingSlotCreationForm
from django.conf import settings
from django.http import JsonResponse


# Create your views here.
#@login_required(login_url="login") #check in core.urls.py login name should exist..
@role_required(allowed_roles=["owner"]) #check in core.urls.py login name should exist..
def ownerDashboardView(request):
    return render(request,"parking/owner/owner_dashboard.html")

#@login_required(login_url="login")
@role_required(allowed_roles=["user"]) #check in core.urls.py login name should exist.. 
def userDashboardView(request):
    return render(request,"parking/user/user_dashboard.html")


def createParking(request):
    if request.method =="POST":
        print(request.POST)
        form = ParkingSlotCreationForm(request.POST,request.FILES)
        if form.is_valid():
            form.save()
            return redirect("owner_dashboard")
            #return render(request,"htm",{parkings:parking})
    else:
        form = ParkingSlotCreationForm()
    return render(request,"parking/owner/create_parking.html",{"form":form})



def booking(request):
    return render(request,"parking/user/booking.html")



from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .decorators import role_required
from .forms import ParkingSlotCreationForm
from .models import Booking, ParkingSlot, ParkingArea
from django.db.models import Q, Sum
from datetime import date

@login_required
@role_required(allowed_roles=["owner"])
def owner_dashboard(request):
    # Filter everything by the logged-in owner
    owner_bookings = Booking.objects.filter(slot__area__owner=request.user)
    owner_slots = ParkingSlot.objects.filter(area__owner=request.user)
    
    total_slots = owner_slots.count()
    available_slots = owner_slots.filter(is_available=True).count()

    # Safe Revenue Calculation
    today_revenue = owner_bookings.filter(
        created_at__date=date.today(),
        status='Completed'
    ).aggregate(Sum('total_amount'))['total_amount__sum'] or 0

    # Safe Occupancy Calculation
    occupancy_percent = 0
    if total_slots > 0:
        occupied_slots = total_slots - available_slots
        occupancy_percent = (occupied_slots / total_slots) * 100

    context = {
        'total_bookings': owner_bookings.count(),
        'today_revenue': today_revenue,
        'available_slots': available_slots,
        'total_slots': total_slots,
        'recent_bookings': owner_bookings.order_by('-created_at')[:5],
        'occupancy_percent': round(occupancy_percent, 1),
    }
    return render(request, 'parking/owner/owner_dashboard.html', context)

@login_required
@role_required(allowed_roles=["owner"])
def total_bookings(request):
    bookings = Booking.objects.filter(slot__area__owner=request.user)

    search_query = request.GET.get('search')
    if search_query:
        bookings = bookings.filter(
            Q(user__username__icontains=search_query) | 
            Q(user__first_name__icontains=search_query) |
            Q(slot__slot_number__icontains=search_query)
        )

    status_filter = request.GET.get('status')
    if status_filter:
        bookings = bookings.filter(status=status_filter)

    return render(request, 'parking/owner/totalbooks.html', {'bookings': bookings})

def createParking(request):
    if request.method =="POST":
        form = ParkingSlotCreationForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("owner_dashboard")
    else:
        form = ParkingSlotCreationForm()
    return render(request, "parking/owner/create_parking.html", {"form": form})



# views.py
from django.shortcuts import get_object_or_404, redirect
from .models import ParkingSlot, Booking
from .forms import ParkingSlotEditForm

@login_required
@role_required(allowed_roles=["owner"])
def slot_detail(request, slot_id):
    slot = get_object_or_404(ParkingSlot, id=slot_id, area__owner=request.user)
    slot_bookings = Booking.objects.filter(slot=slot).order_by('-created_at')
    
    if request.method == "POST":
        form = ParkingSlotEditForm(request.POST, instance=slot)
        if form.is_valid():
            form.save()
            return redirect('slot_detail', slot_id=slot.id)
    else:
        form = ParkingSlotEditForm(instance=slot)

    context = {
        'slot': slot,
        'bookings': slot_bookings,
        'form': form,
    }
    return render(request, 'parking/owner/slot_detail.html', context)



from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import ParkingAreaCreateForm
from .decorators import role_required

@login_required
@role_required(allowed_roles=["owner"])
def add_parking_area(request):
    if request.method == "POST":
        form = ParkingAreaCreateForm(request.POST)
        if form.is_valid():
            # Don't save yet, we need to attach the owner
            parking_area = form.save(commit=False)
            parking_area.owner = request.user
            
            parking_area = form.save()
            for i in range(1, parking_area.total_slots + 1):
                ParkingSlot.objects.create(
                area=parking_area,
                slot_number=f"S-{i}",
                price_per_hour=50.00 # Default price
            )
            return redirect('owner_dashboard') 
    else:
        form = ParkingAreaCreateForm()
    
    return render(request, 'parking/owner/add_parking.html', {'form': form})


from django.db.models import Q

@login_required
@role_required(allowed_roles=["owner"])
def total_bookings(request):
    # Get all bookings belonging to slots owned by this user
    bookings = Booking.objects.filter(slot__area__owner=request.user)
    print(bookings)

    # Search Logic
    query = request.GET.get('search')
    if query:
        bookings = bookings.filter(
            Q(user__username__icontains=query) | 
            Q(slot__slot_number__icontains=query)
        )

    # Status Filter Logic
    status_filter = request.GET.get('status')
    if status_filter:
        bookings = bookings.filter(status=status_filter)

    return render(request, 'parking/owner/totalbooks.html', {
        'bookings': bookings,
        'current_status': status_filter
    })


@login_required
@role_required(allowed_roles=["owner"])
# Double check your view looks exactly like this
# Make sure your view ends EXACTLY like this with ONE return
def add_slot(request):
    user = request.user
    if request.method == "POST":
        form = ParkingSlotCreationForm(request.POST, user=user)
        if form.is_valid():
            form.save()
            return redirect('owner_dashboard')
    else:
        form = ParkingSlotCreationForm(user=user)
    
    # ENSURE THIS IS THE ONLY RENDER CALL
    return render(request, 'parking/owner/add_slot.html', {'form': form})

from django.contrib.auth import get_user_model
from django.db.models import Max

User = get_user_model()

@login_required
@role_required(allowed_roles=["owner"])
def registered_users_list(request):
    # Find all users who have booked at least one of this owner's slots
    # We use .distinct() so a user doesn't appear twice if they booked twice
    customer_ids = Booking.objects.filter(
        slot__area__owner=request.user
    ).values_list('user_id', flat=True).distinct()
    
    customers = User.objects.filter(id__in=customer_ids).annotate(
        last_booking=Max('booking__created_at')
    ).order_by('-last_booking')

    # Search functionality
    query = request.GET.get('search')
    if query:
        customers = customers.filter(
            Q(username__icontains=query) | 
            Q(first_name__icontains=query) | 
            Q(email__icontains=query)
        )

    return render(request, 'parking/owner/registered_users.html', {
        'customers': customers,
        'query': query
    })

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q
from django.db.models.functions import TruncMonth
from .models import Booking, ParkingArea

@login_required
def earnings_report(request):
    # Filter only 'Completed' bookings for the current owner's parking areas
    base_query = Booking.objects.filter(
        slot__area__owner=request.user, 
        status='Completed'
    )

    # 1. Total Revenue Calculation
    total_revenue = base_query.aggregate(Sum('total_amount'))['total_amount__sum'] or 0

    # 2. Revenue Breakdown by Parking Area
    # We annotate each area with the sum of its slots' successful bookings
    area_performance = ParkingArea.objects.filter(owner=request.user).annotate(
        total_earned=Sum('slots__booking__total_amount', filter=Q(slots__booking__status='Completed')),
        booking_count=Count('slots__booking', filter=Q(slots__booking__status='Completed'))
    ).order_by('-total_earned')

    # 3. Monthly Earnings Trend
    monthly_trend = base_query.annotate(month=TruncMonth('created_at')).values('month').annotate(
        monthly_total=Sum('total_amount'),
        monthly_count=Count('id')
    ).order_by('-month')

    context = {
        'total_revenue': total_revenue,
        'area_performance': area_performance,
        'monthly_trend': monthly_trend,
    }
    return render(request, 'parking/owner/earnings.html', context)





from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import OwnerProfileForm

@login_required
# Optional: add your @role_required(allowed_roles=["owner"]) decorator here
def owner_settings(request):
    # 'instance=request.user' tells Django to fill the form with the current user's data
    if request.method == 'POST':
        form = OwnerProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated successfully!")
            return redirect('owner_settings')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = OwnerProfileForm(instance=request.user)
    
    context = {
        'form': form,
        'page_title': 'Account Settings'
    }
    return render(request, 'parking/owner/settings.html', context)


# parking/views.py
from django.shortcuts import render
from .models import ParkingArea
from .forms import ParkingSearchForm

def find_parking(request):
    form = ParkingSearchForm(request.GET or None)
    results = ParkingArea.objects.all()

    if form.is_valid():
        city = form.cleaned_data.get('city')
        if city:
            results = results.filter(city__icontains=city)

    context = {
        'form': form,
        'results': results,
    }
    return render(request, 'parking/user/find_parking.html', context)


# views.py
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import ContactForm

def contact_us(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            # Here you would typically send an email
            messages.success(request, "Thank you! Your message has been sent.")
            return redirect('contact_us')
    else:
        form = ContactForm()
    
    return render(request, 'core/contact.html', {'form': form})



# parking/views.py
from .forms import VehicleForm

@role_required(allowed_roles=['user'])
def add_vehicle(request):
    if request.method == 'POST':
        form = VehicleForm(request.POST)
        if form.is_valid():
            vehicle = form.save(commit=False)
            vehicle.user = request.user  # Link the vehicle to the logged-in user
            vehicle.save()
            return redirect('user_dashboard')
    else:
        form = VehicleForm()
    return render(request, 'parking/user/add_vehicle.html', {'form': form})



# core/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import UserProfileForm

@login_required
def update_profile(request):
    if request.method == 'POST':
        # instance=request.user links the form to the currently logged-in user
        form = UserProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated successfully!")
            return redirect('user_dashboard') 
    else:
        form = UserProfileForm(instance=request.user)
    
    return render(request, 'parking/user/update_profile.html', {'form': form})



# parking/views.py


# parking/views.py
from django.shortcuts import render, get_object_or_404
from .models import ParkingSlot, Booking

def slot_detail(request, slot_id):
    # 1. Fetch the specific slot or 404 if it doesn't exist
    slot = get_object_or_404(ParkingSlot, id=slot_id)
    
    # 2. Get the history for the logged-in user for THIS specific slot
    user_bookings = Booking.objects.filter(slot=slot, user=request.user).order_by('-created_at')
    
    return render(request, 'parking/user/slot_detail.html', {
        'slot': slot,
        'user_bookings': user_bookings
    })





from django.contrib.auth.decorators import login_required
from .models import Booking

@login_required
def user_bookings(request):
    # Fetch all bookings for this user, newest first
    bookings = Booking.objects.filter(user=request.user).order_by('-created_at')
    
    return render(request, 'parking/user/my_bookings.html', {
        'bookings': bookings
    })



# parking/views.py
from django.contrib.auth.decorators import login_required
from .models import ParkingSlot, Vehicle, Booking
from django.utils import timezone
from datetime import timedelta

from django.utils.dateparse import parse_datetime
from decimal import Decimal

@login_required
def book_slot(request, slot_id):
    slot = get_object_or_404(ParkingSlot, id=slot_id)
    vehicles = Vehicle.objects.filter(user=request.user)
    
    if request.method == 'POST':
        vehicle_id = request.POST.get('vehicle')
        start_str = request.POST.get('start_time')
        end_str = request.POST.get('end_time')
        
        # Convert HTML datetime-local strings to Python datetime objects
        start_time = parse_datetime(start_str)
        end_time = parse_datetime(end_str)
        
        vehicle = get_object_or_404(Vehicle, id=vehicle_id, user=request.user)
        
        # Calculate duration and price
        duration = end_time - start_time
        duration_in_hours = Decimal(duration.total_seconds() / 3600)
        total_amount = round(slot.price_per_hour * duration_in_hours, 2)
        
        Booking.objects.create(
            user=request.user,
            slot=slot,
            vehicle=vehicle,
            start_time=start_time,
            end_time=end_time,
            total_amount=total_amount,
            status='Pending'
        )
        
        # DO NOT set slot.is_available = False here. 
        # We will use the 'check_occupancy' logic instead so other times remain bookable.
        
        return redirect('my_bookings')

    return render(request, 'parking/user/book_slot.html', {
        'slot': slot,
        'vehicles': vehicles
    })


from django.shortcuts import render, get_object_or_404
from .models import ParkingArea

def area_slots(request, area_id):
    area = get_object_or_404(ParkingArea, id=area_id)
    
    # Get all slots for this area
    all_slots = list(area.slots.all())
    
    # Sort: Available slots (False) come first, Occupied (True) come last
    all_slots.sort(key=lambda x: x.is_currently_occupied())
    
    # Categorize while keeping the order
    premium = [s for s in all_slots if s.slot_type == 'Premium']
    general = [s for s in all_slots if s.slot_type == 'General']
    
    return render(request, 'parking/user/area_slots.html', {
        'area': area,
        'premium_slots': premium,
        'general_slots': general,
    })



# parking/views.py
from django.shortcuts import render, redirect, get_object_or_404
from .models import Vehicle
from .forms import VehicleForm

@login_required
def my_vehicles(request):
    # Show all vehicles belonging to the logged-in user
    vehicles = Vehicle.objects.filter(user=request.user)
    return render(request, 'parking/user/my_vehicles.html', {'vehicles': vehicles})

@login_required
def update_vehicle(request, vehicle_id):
    # Ensure the user can only edit THEIR own vehicle
    vehicle = get_object_or_404(Vehicle, id=vehicle_id, user=request.user)
    
    if request.method == 'POST':
        form = VehicleForm(request.POST, instance=vehicle)
        if form.is_valid():
            form.save()
            return redirect('my_vehicles')
    else:
        form = VehicleForm(instance=vehicle)
    
    return render(request, 'parking/user/update_vehicle.html', {'form': form, 'vehicle': vehicle})


@login_required
def delete_vehicle(request, vehicle_id):
    # Only allow the owner of the vehicle to delete it
    vehicle = get_object_or_404(Vehicle, id=vehicle_id, user=request.user)
    
    if request.method == "POST":
        vehicle.delete()
        messages.success(request, "Vehicle removed successfully.")
        return redirect('my_vehicles')
    
    # If they try to access via GET, just send them back
    return redirect('my_vehicles')

from django.shortcuts import render, get_object_or_404
from .models import Booking

def booking_details(request, booking_id):
    # Fetch the specific booking and ensure it belongs to the logged-in user
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    return render(request, 'parking/user/view_detail.html', {'booking': booking})