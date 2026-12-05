# File: project/urls.py
# Author: Tae Yeung Kim (kimty@bu.edu), 12/05/2026
# Description: URL patterns for the project application

from django.urls import path
from .views import *
from django.contrib.auth import views as auth_views

urlpatterns = [
    # Main dashboard and recommendations
    path('', DashboardListView.as_view(), name="project_dashboard"),
    path('today/', todays_pick, name="project_today"),
    # Paper and keyword views
    path('paper/<int:pk>/', PaperDetailView.as_view(), name="project_paper_detail"),
    path('paper/new/', CreatePaperView.as_view(), name="project_add_paper"),
    path('keyword/new/', CreateKeywordView.as_view(), name="project_add_keyword"),
    # Review CRUD views
    path('paper/<int:pk>/review/new/', CreateReviewView.as_view(), name="project_create_review"),
    path('review/<int:pk>/edit/', UpdateReviewView.as_view(), name="project_update_review"),
    path('review/<int:pk>/delete/', DeleteReviewView.as_view(), name="project_delete_review"),
    # Authentication URLs
    path('login/', auth_views.LoginView.as_view(template_name="project/login.html", next_page="project_dashboard"), name="project_login"),
    path('logout/', auth_views.LogoutView.as_view(next_page="project_login"), name="project_logout"),
    path('register/', RegisterView.as_view(), name="project_register"),
] 