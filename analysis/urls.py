# analysis/urls.py

from django.urls import path
from . import views
from .views import DashboardView, CreationView, DetailView, AnalyticsView, AddInfluencerView, AllInfluencersView, NetworkView

urlpatterns = [
    path('', views.DashboardView.as_view(), name='dashboard'),
    path('analytics/', views.AnalyticsView.as_view(), name='analytics'),
    path('add/', views.AddInfluencerView.as_view(), name='add_influencer'),
    path('influencers/', views.AllInfluencersView.as_view(), name='all_influencers'),
    path('network/', views.NetworkView.as_view(), name='network'),
    path('network/refresh/', views.refresh_connections, name='refresh_connections'),
    path('network/connect/', views.add_connection, name='add_connection'),
    path('network/disconnect/', views.delete_connection, name='delete_connection'),
    path('creation/', views.CreationView.as_view(), name='creation'),  # Legacy
    path('detail/<str:influenceur_nom>/', views.DetailView.as_view(), name='detail'),
    path('delete/<str:influenceur_nom>/', views.delete_influenceur, name='delete_influenceur'),
    path('delete-follower/<str:follower_nom>/', views.delete_follower, name='delete_follower'),
]
