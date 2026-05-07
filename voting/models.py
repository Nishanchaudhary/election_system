import uuid
from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from accounts.models import Voter, Candidate
from elections.models import Election

class VoteToken(models.Model):
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    voter = models.OneToOneField(Voter, on_delete=models.CASCADE, related_name='vote_token')
    election = models.ForeignKey(Election, on_delete=models.CASCADE, related_name='tokens')
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    
    class Meta:
        db_table = 'vote_tokens'
        unique_together = ('voter', 'election')
    
    def __str__(self):
        return f"Token for {self.voter.full_name} - {self.election.title}"
    
    def is_valid(self):
        """Check if token is valid (not used and not expired)"""
        return not self.is_used and self.expires_at > timezone.now()

class Vote(models.Model):
    voter = models.ForeignKey(Voter, on_delete=models.CASCADE, related_name='votes')
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name='votes')
    election = models.ForeignKey(Election, on_delete=models.CASCADE, related_name='votes')
    token = models.OneToOneField(VoteToken, on_delete=models.CASCADE, related_name='vote')
    voted_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'votes'
        verbose_name = 'Vote'
        verbose_name_plural = 'Votes'
        unique_together = ('voter', 'election')
        ordering = ['-voted_at']
    
    def __str__(self):
        return f"{self.voter.full_name} voted for {self.candidate.full_name}"
    
    def clean(self):
        """Validate vote conditions"""
        # Check if election exists and has dates
        if not self.election.start_date or not self.election.end_date:
            raise ValidationError('This election does not have valid dates configured.')
        
        if not self.election.is_active:
            raise ValidationError('This election is not active.')
        
        if not self.election.is_ongoing:
            raise ValidationError('Voting is not open for this election.')
        
        if not self.voter.is_approved:
            raise ValidationError('Voter is not approved.')
        
        if not self.candidate.is_approved:
            raise ValidationError('Candidate is not approved.')
        
        if self.token.is_used:
            raise ValidationError('This token has already been used.')
        
        if not self.token.is_valid():
            raise ValidationError('This token has expired.')
    
    def save(self, *args, **kwargs):
        self.clean()
        self.token.is_used = True
        self.token.save()
        super().save(*args, **kwargs)

class VoteResult(models.Model):
    election = models.ForeignKey(Election, on_delete=models.CASCADE, related_name='results')
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name='results')
    total_votes = models.IntegerField(default=0)
    constituency = models.CharField(max_length=200, blank=True, null=True)
    calculated_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'vote_results'
        verbose_name = 'Vote Result'
        verbose_name_plural = 'Vote Results'
        unique_together = ('election', 'candidate', 'constituency')
    
    def __str__(self):
        return f"{self.candidate.full_name}: {self.total_votes} votes"