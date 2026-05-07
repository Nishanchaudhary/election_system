from django.urls import path
from . import views

app_name = 'elections'

urlpatterns = [
    path('', views.election_list, name='list'),
    path('<int:pk>/', views.election_detail, name='detail'),
    path('candidates/', views.candidates_list, name='candidates_list'),
    path('candidate/<int:pk>/', views.candidate_detail, name='candidate_detail'),
]