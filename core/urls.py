
from django.contrib import admin
from django.urls import path,include
from . import views

urlpatterns = [
    path('signup/',views.userSignupView,name='signup'),
    path('login/', views.userLoginView, name='login'),
    path('logout/', views.userLogoutView, name='logout'),
    path('home/', views.home, name='home'),
    path('contact/', views.contact_us, name='contact'),
]
