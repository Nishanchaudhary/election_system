from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.utils import timezone
from .models import Election, ElectionCandidate
from accounts.models import Candidate

def election_list(request):
    elections = Election.objects.filter(is_active=True)
    
    upcoming = elections.filter(start_date__gt=timezone.now()) if hasattr(elections, 'filter') else []
    ongoing = elections.filter(start_date__lte=timezone.now(), end_date__gte=timezone.now()) if hasattr(elections, 'filter') else []
    completed = elections.filter(end_date__lt=timezone.now()) if hasattr(elections, 'filter') else []
    
    context = {
        'upcoming': upcoming,
        'ongoing': ongoing,
        'completed': completed,
    }
    return render(request, 'elections/election_list.html', context)

def election_detail(request, pk):
    election = get_object_or_404(Election, pk=pk)
    candidates = ElectionCandidate.objects.filter(election=election).select_related('candidate')
    
    context = {
        'election': election,
        'candidates': candidates,
    }
    return render(request, 'elections/election_detail.html', context)

def candidates_list(request):
    candidates = Candidate.objects.filter(status='APPROVED')
    paginator = Paginator(candidates, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'elections/candidates_list.html', {'page_obj': page_obj})

def candidate_detail(request, pk):
    candidate = get_object_or_404(Candidate, pk=pk, status='APPROVED')
    return render(request, 'elections/candidate_detail.html', {'candidate': candidate})