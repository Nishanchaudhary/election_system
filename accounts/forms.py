from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, Voter, Candidate

class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
        'placeholder': 'Username'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
        'placeholder': 'Password'
    }))

class VoterRegistrationForm(UserCreationForm):
    full_name = forms.CharField(max_length=150, required=True)
    citizenship_number = forms.CharField(max_length=50, required=True)
    date_of_birth = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    province = forms.ChoiceField(choices=Voter.PROVINCE_CHOICES)
    district = forms.CharField(max_length=100)
    municipality = forms.CharField(max_length=100)
    ward = forms.IntegerField(min_value=1, max_value=32)
    citizenship_image = forms.ImageField(required=True)
    profile_image = forms.ImageField(required=False)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'phone_number', 'password1', 'password2']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            if field not in ['citizenship_image', 'profile_image']:
                self.fields[field].widget.attrs.update({
                    'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent'
                })

class CandidateRegistrationForm(UserCreationForm):
    full_name = forms.CharField(max_length=150, required=True)
    party_name = forms.CharField(max_length=150, required=True)
    election_area = forms.CharField(max_length=150, required=True)
    manifesto = forms.CharField(widget=forms.Textarea(attrs={'rows': 5}))
    symbol = forms.ImageField(required=True)
    photo = forms.ImageField(required=True)
    party_symbol = forms.ImageField(required=False)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'phone_number', 'password1', 'password2']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            if field not in ['symbol', 'photo', 'party_symbol', 'manifesto']:
                self.fields[field].widget.attrs.update({
                    'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent'
                })
        self.fields['manifesto'].widget.attrs.update({
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent'
        })