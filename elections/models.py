from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone

class Election(models.Model):
    ELECTION_TYPE = (
        ('LOCAL', 'Local Level'),
        ('PROVINCIAL', 'Provincial Assembly'),
        ('FEDERAL', 'Federal Parliament'),
    )
    
    title = models.CharField(max_length=200, help_text="Election title (e.g., General Election 2080)")
    election_type = models.CharField(max_length=20, choices=ELECTION_TYPE)
    description = models.TextField(blank=True, null=True)
    
    start_date = models.DateTimeField(
        null=True, 
        blank=True, 
        help_text="Leave empty for draft elections. Format: YYYY-MM-DD HH:MM:SS"
    )
    end_date = models.DateTimeField(
        null=True, 
        blank=True, 
        help_text="Leave empty for draft elections. Must be after start date."
    )
    
    is_active = models.BooleanField(default=False, help_text="Election must have valid dates to be activated")
    is_result_declared = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'elections'
        verbose_name = 'Election'
        verbose_name_plural = 'Elections'
        ordering = ['-start_date']
    
    def __str__(self):
        return f"{self.title} ({self.get_election_type_display()})"
    
    def clean(self):
        # Only validate if both dates are provided
        if self.start_date and self.end_date:
            if self.start_date >= self.end_date:
                raise ValidationError('End date must be after start date.')
            
            if self.start_date < timezone.now() and self.is_active:
                raise ValidationError('Cannot activate an election that started in the past.')
    
    @property
    def is_ongoing(self):
        """Check if election is currently ongoing"""
        now = timezone.now()
        # Return False if dates are not set
        if not self.start_date or not self.end_date:
            return False
        return self.start_date <= now <= self.end_date
    
    @property
    def is_upcoming(self):
        """Check if election is upcoming"""
        now = timezone.now()
        # Return False if start_date is not set
        if not self.start_date:
            return False
        return now < self.start_date
    
    @property
    def is_completed(self):
        """Check if election is completed"""
        now = timezone.now()
        # Return False if end_date is not set
        if not self.end_date:
            return False
        return now > self.end_date
    
    @property
    def status(self):
        """Get election status as string"""
        if self.is_upcoming:
            return 'Upcoming'
        elif self.is_ongoing:
            return 'Ongoing'
        elif self.is_completed:
            return 'Completed'
        else:
            return 'Draft'  # For elections without dates set


class ElectionCandidate(models.Model):
    election = models.ForeignKey(Election, on_delete=models.CASCADE, related_name='candidates')
    candidate = models.ForeignKey('accounts.Candidate', on_delete=models.CASCADE, related_name='elections')
    constituency = models.CharField(max_length=200, help_text="Specific constituency for this election")
    symbol_number = models.IntegerField(blank=True, null=True, help_text="Ballot symbol number")
    
    class Meta:
        db_table = 'election_candidates'
        verbose_name = 'Election Candidate'
        verbose_name_plural = 'Election Candidates'
        unique_together = ('election', 'candidate', 'constituency')
    
    def __str__(self):
        return f"{self.candidate.full_name} - {self.election.title}"