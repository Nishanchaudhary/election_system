from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import VoteToken, Vote, VoteResult

@admin.register(VoteToken)
class VoteTokenAdmin(ModelAdmin):
    list_display = ['voter', 'election', 'is_used', 'expires_at', 'created_at']
    list_filter = ['is_used', 'election']
    search_fields = ['voter__full_name', 'token']
    readonly_fields = ['token']

@admin.register(Vote)
class VoteAdmin(ModelAdmin):
    list_display = ['voter', 'candidate', 'election', 'voted_at']
    list_filter = ['election', 'voted_at']
    search_fields = ['voter__full_name', 'candidate__full_name']
    readonly_fields = ['voted_at']

@admin.register(VoteResult)
class VoteResultAdmin(ModelAdmin):
    list_display = ['election', 'candidate', 'total_votes', 'constituency']
    list_filter = ['election', 'constituency']
    search_fields = ['candidate__full_name']
    readonly_fields = ['calculated_at']