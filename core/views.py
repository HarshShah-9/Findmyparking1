from django.shortcuts import render,redirect,HttpResponse
from .forms import UserSignupForm,UserLoginForm
from django.contrib.auth import authenticate,login
from django.core.mail import send_mail
from django.conf import settings

# Create your views here.
def userSignupView(request):
    if request.method =="POST":
      form = UserSignupForm(request.POST or None)
      if form.is_valid():
        form.save()
        return redirect('login') #error
      else:
        print(form.errors)
        return render(request,'core/signup.html',{'form':form})  
    else:
        form = UserSignupForm()
        return render(request,'core/signup.html',{'form':form})


def userLoginView(request):
  if request.method =="POST":
    form = UserLoginForm(request.POST or None)
    if form.is_valid():
      print("Form is valid")
      print(form.cleaned_data)
      email = form.cleaned_data['email']
      password = form.cleaned_data['password']
      user = authenticate(request,email=email,password=password) #it will check in database..
      print(f"User found: {user}") # If this prints 'None', authentication failed
      if user:
        login(request,user)
        if user.role == "owner":
          return redirect("owner_dashboard") #parking.urls.py name...
        elif user.role == "user":
          return redirect("user_dashboard") #parking.urls.py name...
      else:
        return render(request,'core/login.html',{'form':form})  
    
  else:
    form = UserLoginForm()
    return render(request,'core/login.html',{'form':form})
  
# core/views.py

def home(request):
    # If a user is already logged in, we can optionally 
    # redirect them to their specific dashboard immediately
    if request.user.is_authenticated:
        if request.user.role == 'owner':
            return redirect('owner_dashboard')
        else:
            return redirect('user_dashboard')
    return render(request, 'core/home.html')

from django.contrib.auth import logout
from django.shortcuts import redirect

def userLogoutView(request):
    logout(request)
    return redirect('login')  # Redirect to login page after logging out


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