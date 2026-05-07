from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from unfold.admin import ModelAdmin
from unfold.decorators import display
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import User, Voter, Candidate


@admin.register(User)
class CustomUserAdmin(UserAdmin, ModelAdmin):
    list_display = ['username', 'email', 'role_display', 'is_verified_display', 'is_active']
    list_filter = ['role', 'is_verified', 'is_active']
    search_fields = ['username', 'email', 'phone_number']
    list_per_page = 25
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'email', 'phone_number')}),
        ('Permissions', {'fields': ('role', 'is_verified', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important Dates', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'role', 'is_verified'),
        }),
    )
    
    @display(description='Role', label=True)
    def role_display(self, obj):
        if obj.role == 'ADMIN':
            return mark_safe('<span class="bg-red-100 text-red-800 px-2 py-1 rounded">Admin</span>')
        elif obj.role == 'VOTER':
            return mark_safe('<span class="bg-blue-100 text-blue-800 px-2 py-1 rounded">Voter</span>')
        else:
            return mark_safe('<span class="bg-green-100 text-green-800 px-2 py-1 rounded">Candidate</span>')
    
    @display(description='Verified', boolean=True)
    def is_verified_display(self, obj):
        return obj.is_verified
    
    actions = ['verify_users']
    
    @admin.action(description='Verify selected users')
    def verify_users(self, request, queryset):
        updated = queryset.update(is_verified=True)
        self.message_user(request, f'{updated} users have been verified.')


@admin.register(Voter)
class VoterAdmin(ModelAdmin):
    list_display = ['full_name', 'citizenship_number', 'province', 'status_badge', 'age', 'created_at']
    list_filter = ['status', 'province', 'created_at']
    search_fields = ['full_name', 'citizenship_number', 'user__email']
    list_per_page = 25
    readonly_fields = ['citizenship_image_preview', 'profile_image_preview']
    
    fieldsets = (
        ('Personal Information', {
            'fields': ('user', 'full_name', 'citizenship_number', 'date_of_birth')
        }),
        ('Address', {
            'fields': ('province', 'district', 'municipality', 'ward')
        }),
        ('Documents', {
            'fields': ('citizenship_image_preview', 'citizenship_image', 'profile_image_preview', 'profile_image')
        }),
        ('Status', {
            'fields': ('status', 'rejection_reason')
        }),
    )
    
    def citizenship_image_preview(self, obj):
        if obj.citizenship_image:
            return format_html('<img src="{}" width="200" height="150" style="object-fit: cover; border-radius: 8px;" />', obj.citizenship_image.url)
        return mark_safe('<span class="text-gray-500">No image</span>')
    citizenship_image_preview.short_description = 'Citizenship Document'
    
    def profile_image_preview(self, obj):
        if obj.profile_image:
            return format_html('<img src="{}" width="80" height="80" style="object-fit: cover; border-radius: 50%;" />', obj.profile_image.url)
        return mark_safe('<span class="text-gray-500">No image</span>')
    profile_image_preview.short_description = 'Profile Photo'
    
    def status_badge(self, obj):
        if obj.status == 'PENDING':
            return mark_safe('<span class="bg-yellow-100 text-yellow-800 px-2 py-1 rounded">Pending</span>')
        elif obj.status == 'APPROVED':
            return mark_safe('<span class="bg-green-100 text-green-800 px-2 py-1 rounded">Approved</span>')
        else:
            return mark_safe('<span class="bg-red-100 text-red-800 px-2 py-1 rounded">Rejected</span>')
    status_badge.short_description = 'Status'
    
    actions = ['approve_voters', 'reject_voters']
    
    @admin.action(description='Approve selected voters')
    def approve_voters(self, request, queryset):
        updated = queryset.update(status='APPROVED')
        for voter in queryset:
            if voter.user:
                voter.user.is_verified = True
                voter.user.save()
        self.message_user(request, f'{updated} voters have been approved.')
    
    @admin.action(description='Reject selected voters')
    def reject_voters(self, request, queryset):
        for voter in queryset:
            voter.status = 'REJECTED'
            voter.save()
            if voter.user:
                voter.user.is_verified = False
                voter.user.save()
        self.message_user(request, f'{queryset.count()} voters have been rejected.')


@admin.register(Candidate)
class CandidateAdmin(ModelAdmin):
    list_display = ['full_name', 'party_name', 'election_area', 'status_badge', 'created_at']
    list_filter = ['status', 'party_name', 'created_at']
    search_fields = ['full_name', 'party_name', 'user__email']
    list_per_page = 25
    readonly_fields = ['party_symbol_preview', 'symbol_preview', 'photo_preview']
    
    fieldsets = (
        ('Candidate Information', {
            'fields': ('user', 'full_name')
        }),
        ('Party Details', {
            'fields': ('party_name', 'party_symbol_preview', 'party_symbol')
        }),
        ('Election Details', {
            'fields': ('election_area', 'manifesto', 'symbol_preview', 'symbol', 'photo_preview', 'photo')
        }),
        ('Status', {
            'fields': ('status', 'rejection_reason')
        }),
    )
    
    def party_symbol_preview(self, obj):
        if obj.party_symbol:
            return format_html('<img src="{}" width="80" height="80" style="object-fit: contain;" />', obj.party_symbol.url)
        return mark_safe('<span class="text-gray-500">No symbol</span>')
    party_symbol_preview.short_description = 'Party Symbol'
    
    def symbol_preview(self, obj):
        if obj.symbol:
            return format_html('<img src="{}" width="80" height="80" style="object-fit: contain;" />', obj.symbol.url)
        return mark_safe('<span class="text-gray-500">No symbol</span>')
    symbol_preview.short_description = 'Election Symbol'
    
    def photo_preview(self, obj):
        if obj.photo:
            return format_html('<img src="{}" width="80" height="80" style="object-fit: cover; border-radius: 50%;" />', obj.photo.url)
        return mark_safe('<span class="text-gray-500">No photo</span>')
    photo_preview.short_description = 'Candidate Photo'
    
    def status_badge(self, obj):
        if obj.status == 'PENDING':
            return mark_safe('<span class="bg-yellow-100 text-yellow-800 px-2 py-1 rounded">Pending</span>')
        elif obj.status == 'APPROVED':
            return mark_safe('<span class="bg-green-100 text-green-800 px-2 py-1 rounded">Approved</span>')
        else:
            return mark_safe('<span class="bg-red-100 text-red-800 px-2 py-1 rounded">Rejected</span>')
    status_badge.short_description = 'Status'
    
    actions = ['approve_candidates', 'reject_candidates']
    
    @admin.action(description='Approve selected candidates')
    def approve_candidates(self, request, queryset):
        updated = queryset.update(status='APPROVED')
        for candidate in queryset:
            if candidate.user:
                candidate.user.is_verified = True
                candidate.user.save()
        self.message_user(request, f'{updated} candidates have been approved.')
    
    @admin.action(description='Reject selected candidates')
    def reject_candidates(self, request, queryset):
        for candidate in queryset:
            candidate.status = 'REJECTED'
            candidate.save()
            if candidate.user:
                candidate.user.is_verified = False
                candidate.user.save()
        self.message_user(request, f'{queryset.count()} candidates have been rejected.')