from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from phonenumber_field.modelfields import PhoneNumberField
from .utils import validate_citizenship_number, validate_age

class User(AbstractUser):
    ROLE_CHOICES = (
        ('ADMIN', 'Admin'),
        ('VOTER', 'Voter'),
        ('CANDIDATE', 'Candidate'),
    )
    
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='VOTER')
    is_verified = models.BooleanField(default=False)
    phone_number = PhoneNumberField(region='NP', blank=True, null=True)
    email = models.EmailField(unique=True)
    
    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class Voter(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    )
    
    PROVINCE_CHOICES = (
        ('Province 1', 'Province 1'),
        ('Madhesh Province', 'Madhesh Province'),
        ('Bagmati Province', 'Bagmati Province'),
        ('Gandaki Province', 'Gandaki Province'),
        ('Lumbini Province', 'Lumbini Province'),
        ('Karnali Province', 'Karnali Province'),
        ('Sudurpashchim Province', 'Sudurpashchim Province'),
    )
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='voter_profile')
    full_name = models.CharField(max_length=150)
    citizenship_number = models.CharField(
        max_length=50, 
        unique=True,
        validators=[validate_citizenship_number]
    )
    date_of_birth = models.DateField()
    
    province = models.CharField(max_length=100, choices=PROVINCE_CHOICES)
    district = models.CharField(max_length=100)
    municipality = models.CharField(max_length=100)
    ward = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(32)])
    
    citizenship_image = models.ImageField(upload_to='voters/citizenship/')
    profile_image = models.ImageField(upload_to='voters/profiles/', blank=True, null=True)
    
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    rejection_reason = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'voters'
        verbose_name = 'Voter'
        verbose_name_plural = 'Voters'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.full_name} - {self.citizenship_number}"
    
    def save(self, *args, **kwargs):
        # Validate age before saving
        if self.date_of_birth:
            validate_age(self.date_of_birth)
        super().save(*args, **kwargs)
    
    @property
    def age(self):
        from datetime import date
        today = date.today()
        return today.year - self.date_of_birth.year - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))
    
    @property
    def is_approved(self):
        return self.status == 'APPROVED'


class Candidate(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    )
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='candidate_profile')
    full_name = models.CharField(max_length=150)
    party_name = models.CharField(max_length=150)
    party_symbol = models.ImageField(upload_to='candidates/party_symbols/', blank=True, null=True)
    election_area = models.CharField(max_length=150, help_text="Constituency or election area")
    
    manifesto = models.TextField()
    symbol = models.ImageField(upload_to='candidates/symbols/', help_text="Election symbol")
    photo = models.ImageField(upload_to='candidates/photos/')
    
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    rejection_reason = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'candidates'
        verbose_name = 'Candidate'
        verbose_name_plural = 'Candidates'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.full_name} - {self.party_name}"
    
    @property
    def is_approved(self):
        return self.status == 'APPROVED'