from django import forms
from . models import ParkingSlot

class ParkingSlotCreationForm(forms.ModelForm):
    class Meta:
        model = ParkingSlot
        fields = ['area', 'slot_number', 'slot_type', 'price_per_hour', 'features']
        widgets = {
            'area': forms.Select(attrs={'class': 'form-input'}),
            'slot_number': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. A-101'}),
            'slot_type': forms.Select(attrs={'class': 'form-input'}),
            'price_per_hour': forms.NumberInput(attrs={'class': 'form-input'}),
            'features': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. CCTV, Near Exit'}),
        }

    def __init__(self, *args, **kwargs):
        # 1. Pop 'user' out of kwargs so the parent ModelForm doesn't see it
        user = kwargs.pop('user', None) 
        
        # 2. Call the original __init__
        super(ParkingSlotCreationForm, self).__init__(*args, **kwargs)
        
        # 3. If a user was provided, filter the 'area' dropdown
        if user:
            from .models import ParkingArea
            self.fields['area'].queryset = ParkingArea.objects.filter(owner=user)



# forms.py
from django import forms
from .models import ParkingSlot

class ParkingSlotEditForm(forms.ModelForm):
    class Meta:
        model = ParkingSlot
        fields = ['slot_number', 'slot_type', 'price_per_hour', 'is_available', 'features']
        widgets = {
            'slot_number': forms.TextInput(attrs={'class': 'form-input'}),
            'slot_type': forms.Select(attrs={'class': 'form-input'}),
            'price_per_hour': forms.NumberInput(attrs={'class': 'form-input'}),
            'is_available': forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
            'features': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
        }



# forms.py
from django import forms
from .models import ParkingArea

class ParkingAreaCreateForm(forms.ModelForm):
    class Meta:
        model = ParkingArea
        fields = ['name', 'address', 'city', 'total_slots']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Skyline Plaza Parking'}),
            'address': forms.Textarea(attrs={'class': 'form-input', 'rows': 3, 'placeholder': 'Full street address...'}),
            'city': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'City'}),
            'total_slots': forms.NumberInput(attrs={'class': 'form-input', 'min': '1'}),
        }


# parking/forms.py

def __init__(self, *args, **kwargs):
    user = kwargs.pop('user', None)
    super(ParkingSlotCreationForm, self).__init__(*args, **kwargs)
    
    if user:
        # MOVE THE IMPORT HERE to avoid stale model states
        from .models import ParkingArea
        self.fields['area'].queryset = ParkingArea.objects.filter(owner=user)
    else:
        # Fallback to prevent the cursor error if no user is passed
        from .models import ParkingArea
        self.fields['area'].queryset = ParkingArea.objects.none()

# forms.py
from django import forms

class DateFilterForm(forms.Form):
    start_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-input'}))
    end_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-input'}))



from django import forms
from django.contrib.auth import get_user_model

User = get_user_model()

class OwnerProfileForm(forms.ModelForm):
    class Meta:
        model = User
        # Only use fields that actually exist in your core.User model
        fields = ['first_name', 'last_name', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'First Name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Last Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-input', 'readonly': 'readonly'}),
        }


# parking/forms.py
from django import forms

class ParkingSearchForm(forms.Form):
    city = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter City (e.g. Ahmedabad)',
            'class': 'search-input'
        })
    )


# forms.py
from django import forms

class ContactForm(forms.Form):
    name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={
        'placeholder': 'Your Name', 'class': 'contact-input'
    }))
    email = forms.EmailField(widget=forms.EmailInput(attrs={
        'placeholder': 'Your Email', 'class': 'contact-input'
    }))
    subject = forms.CharField(max_length=200, widget=forms.TextInput(attrs={
        'placeholder': 'Subject', 'class': 'contact-input'
    }))
    message = forms.CharField(widget=forms.Textarea(attrs={
        'placeholder': 'How can we help you?', 'class': 'contact-input', 'rows': 5
    }))




# parking/forms.py
# parking/forms.py
from django import forms
from .models import Vehicle

class VehicleForm(forms.ModelForm):
    class Meta:
        model = Vehicle
        fields = ['vehicle_name', 'vehicle_number', 'vehicle_type']
        widgets = {
            'vehicle_name': forms.TextInput(attrs={
                'class': 'form-input', 
                'placeholder': 'e.g. Honda City'  # <--- Placeholder goes here
            }),
            'vehicle_number': forms.TextInput(attrs={
                'class': 'form-input', 
                'placeholder': 'GJ-01-XX-0000'
            }),
            'vehicle_type': forms.Select(attrs={
                'class': 'form-input'
            }),
        }


# core/forms.py
from django import forms
from .models import User

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'age']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'First Name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Last Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'Email Address'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Phone Number'}),
            'age': forms.NumberInput(attrs={'class': 'form-input', 'placeholder': 'Age'}),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        # Ensure the new email isn't already taken by someone else
        if User.objects.exclude(pk=self.instance.pk).filter(email=email).exists():
            raise forms.ValidationError("This email is already in use.")
        return email