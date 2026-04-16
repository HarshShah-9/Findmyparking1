from django.urls import path
from . import views

urlpatterns = [
    path("owner/",views.ownerDashboardView,name="owner_dashboard"),
    path("user/",views.userDashboardView,name="user_dashboard"),
    path("createparking/",views.createParking,name="create_parking"),
    path('owner/slot/<int:slot_id>/', views.slot_detail, name='slot_detail'),
    path('owner/add-parking/', views.add_parking_area, name='add_parking'),
    path('owner/total-bookings/', views.total_bookings, name='total_bookings'),
    path('owner/add-slot/', views.add_slot, name='add_slot'),
    path("owner/registered-users/", views.registered_users_list, name="registered_users"),
    path("owner/earnings/", views.earnings_report, name="earnings_report"),
    path('owner/settings/', views.owner_settings, name='owner_settings'),




    
    path('user/find-parking/', views.find_parking, name='find_parking'),
    path('user/add-vehicle/', views.add_vehicle, name='add_vehicle'),
    path('update-profile/', views.update_profile, name='update_profile'),
    path('user/slot/<int:slot_id>/', views.slot_detail, name='slot_detail'),
    path('user/slot/<int:slot_id>/book/', views.book_slot, name='book_slot'),
    path('user/my-bookings/', views.user_bookings, name='my_bookings'),
    path('user/area/<int:area_id>/slots/', views.area_slots, name='area_slots'),


  
    path('user/my-vehicles/', views.my_vehicles, name='my_vehicles'),
    path('user/vehicle/update/<int:vehicle_id>/', views.update_vehicle, name='update_vehicle'),
    path('user/vehicle/delete/<int:vehicle_id>/', views.delete_vehicle, name='delete_vehicle'),
    path('user/view-booking/<int:booking_id>/', views.booking_details, name='view_booking'),


]
    
    
