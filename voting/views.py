from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils import timezone
from accounts.models import Voter
from elections.models import Election, ElectionCandidate
from .models import VoteToken, Vote, VoteResult

@login_required
@user_passes_test(lambda u: u.role == 'VOTER')
def cast_vote(request, election_id):
    try:
        voter = request.user.voter_profile
    except Voter.DoesNotExist:
        messages.error(request, 'Voter profile not found.')
        return redirect('home')
    
    election = get_object_or_404(Election, pk=election_id, is_active=True)
    
    if not election.is_ongoing:
        messages.error(request, 'Voting is not open for this election.')
        return redirect('elections:detail', pk=election_id)
    
    if not voter.is_approved:
        messages.error(request, 'Your voter account is not approved yet.')
        return redirect('accounts:voter_dashboard')
    
    # Check if already voted
    if Vote.objects.filter(voter=voter, election=election).exists():
        messages.error(request, 'You have already voted in this election.')
        return redirect('elections:detail', pk=election_id)
    
    # Get valid token
    try:
        token = VoteToken.objects.get(voter=voter, election=election, is_used=False, expires_at__gt=timezone.now())
    except VoteToken.DoesNotExist:
        messages.error(request, 'No valid voting token found. Please contact election commission.')
        return redirect('elections:detail', pk=election_id)
    
    if request.method == 'POST':
        candidate_id = request.POST.get('candidate')
        if not candidate_id:
            messages.error(request, 'Please select a candidate to vote for.')
            return redirect('voting:cast_vote', election_id=election_id)
        
        try:
            election_candidate = ElectionCandidate.objects.get(election=election, candidate_id=candidate_id)
            vote = Vote.objects.create(
                voter=voter,
                candidate=election_candidate.candidate,
                election=election,
                token=token
            )
            messages.success(request, 'Your vote has been cast successfully!')
            return redirect('accounts:voter_dashboard')
        except Exception as e:
            messages.error(request, f'Error casting vote: {str(e)}')
            return redirect('voting:cast_vote', election_id=election_id)
    
    candidates = ElectionCandidate.objects.filter(election=election).select_related('candidate')
    context = {
        'election': election,
        'candidates': candidates,
        'token': token,
    }
    return render(request, 'voting/cast_vote.html', context)

@login_required
def results(request, election_id):
    election = get_object_or_404(Election, pk=election_id)
    if not election.is_completed and not election.is_result_declared:
        messages.info(request, 'Results are not yet available for this election.')
        return redirect('elections:detail', pk=election_id)
    
    results = VoteResult.objects.filter(election=election).order_by('-total_votes')
    
    context = {
        'election': election,
        'results': results,
    }
    return render(request, 'voting/results.html', context)