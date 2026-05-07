from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils import timezone
from django.db import models
from .models import User, Voter, Candidate
from .forms import VoterRegistrationForm, CandidateRegistrationForm, LoginForm

def is_voter(user):
    return user.is_authenticated and user.role == 'VOTER'

def is_candidate(user):
    return user.is_authenticated and user.role == 'CANDIDATE'

def is_admin(user):
    return user.is_authenticated and user.role == 'ADMIN'

def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.username}!')
                return redirect('home')
            else:
                messages.error(request, 'Invalid username or password.')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    
    return render(request, 'accounts/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')

def register_voter(request):
    if request.method == 'POST':
        form = VoterRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password1'])
            user.role = 'VOTER'
            user.save()
            
            voter = Voter.objects.create(
                user=user,
                full_name=form.cleaned_data['full_name'],
                citizenship_number=form.cleaned_data['citizenship_number'],
                date_of_birth=form.cleaned_data['date_of_birth'],
                province=form.cleaned_data['province'],
                district=form.cleaned_data['district'],
                municipality=form.cleaned_data['municipality'],
                ward=form.cleaned_data['ward'],
                citizenship_image=form.cleaned_data['citizenship_image'],
                profile_image=form.cleaned_data.get('profile_image')
            )
            messages.success(request, 'Registration successful! Please wait for admin approval.')
            return redirect('accounts:login')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = VoterRegistrationForm()
    
    return render(request, 'accounts/register_voter.html', {'form': form})

def register_candidate(request):
    if request.method == 'POST':
        form = CandidateRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password1'])
            user.role = 'CANDIDATE'
            user.save()
            
            candidate = Candidate.objects.create(
                user=user,
                full_name=form.cleaned_data['full_name'],
                party_name=form.cleaned_data['party_name'],
                election_area=form.cleaned_data['election_area'],
                manifesto=form.cleaned_data['manifesto'],
                symbol=form.cleaned_data['symbol'],
                photo=form.cleaned_data['photo'],
                party_symbol=form.cleaned_data.get('party_symbol')
            )
            messages.success(request, 'Candidate registration successful! Please wait for admin approval.')
            return redirect('accounts:login')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = CandidateRegistrationForm()
    
    return render(request, 'accounts/register_candidate.html', {'form': form})

@login_required
@user_passes_test(is_voter)
def voter_dashboard(request):
    try:
        voter = request.user.voter_profile
    except Voter.DoesNotExist:
        messages.error(request, 'Voter profile not found.')
        return redirect('home')
    
    # Import here to avoid circular imports
    from voting.models import VoteToken, Vote
    from elections.models import Election
    
    active_elections = Election.objects.filter(is_active=True, is_result_declared=False)
    my_votes = Vote.objects.filter(voter=voter)
    available_tokens = VoteToken.objects.filter(voter=voter, is_used=False, expires_at__gt=timezone.now())
    
    context = {
        'voter': voter,
        'active_elections': active_elections,
        'my_votes': my_votes,
        'available_tokens': available_tokens,
        'is_approved': voter.is_approved,
    }
    return render(request, 'accounts/voter_dashboard.html', context)

@login_required
@user_passes_test(is_candidate)
def candidate_dashboard(request):
    try:
        candidate = request.user.candidate_profile
    except Candidate.DoesNotExist:
        messages.error(request, 'Candidate profile not found.')
        return redirect('home')
    
    # Import here to avoid circular imports
    from voting.models import VoteResult
    
    results = VoteResult.objects.filter(candidate=candidate)
    total_votes = results.aggregate(total=models.Sum('total_votes'))['total'] or 0
    
    context = {
        'candidate': candidate,
        'results': results,
        'total_votes': total_votes,
        'is_approved': candidate.is_approved,
    }
    return render(request, 'accounts/candidate_dashboard.html', context)