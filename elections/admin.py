from django.contrib import admin
from unfold.admin import ModelAdmin
from unfold.decorators import display
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from .models import Election, ElectionCandidate


@admin.register(Election)
class ElectionAdmin(ModelAdmin):
    list_display = ['title', 'election_type', 'start_date', 'end_date', 'status_badge', 'is_active']
    list_filter = ['election_type', 'is_active', 'is_result_declared']
    search_fields = ['title', 'description']
    list_per_page = 25
    readonly_fields = ['status_display']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'election_type', 'description')
        }),
        ('Schedule', {
            'fields': ('start_date', 'end_date', 'status_display')
        }),
        ('Settings', {
            'fields': ('is_active', 'is_result_declared')
        }),
    )
    
    def status_badge(self, obj):
        status = obj.status
        if status == 'Upcoming':
            return mark_safe('<span class="bg-blue-100 text-blue-800 px-2 py-1 rounded">Upcoming</span>')
        elif status == 'Ongoing':
            return mark_safe('<span class="bg-green-100 text-green-800 px-2 py-1 rounded">Ongoing</span>')
        elif status == 'Completed':
            return mark_safe('<span class="bg-gray-100 text-gray-800 px-2 py-1 rounded">Completed</span>')
        else:
            return mark_safe('<span class="bg-yellow-100 text-yellow-800 px-2 py-1 rounded">Draft</span>')
    status_badge.short_description = 'Status'
    
    def status_display(self, obj):
        return mark_safe(f'''
            <div class="space-y-1">
                <p><strong>Status:</strong> {obj.status}</p>
                <p><strong>Ongoing:</strong> {obj.is_ongoing}</p>
                <p><strong>Upcoming:</strong> {obj.is_upcoming}</p>
                <p><strong>Completed:</strong> {obj.is_completed}</p>
            </div>
        ''')
    status_display.short_description = 'Current Status'


@admin.register(ElectionCandidate)
class ElectionCandidateAdmin(ModelAdmin):
    list_display = ['election', 'candidate', 'constituency', 'symbol_number']
    list_filter = ['election', 'constituency']
    search_fields = ['candidate__full_name', 'constituency']