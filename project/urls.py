# File: project/urls.py
# Author: Tae Yeung Kim (kimty@bu.edu), 11/28/2026
# Description: URL patterns for the project application

from django.urls import path
from .views import *
from django.contrib.auth import views as auth_views

urlpatterns = [
    # Main dashboard and recommendations
    path('', DashboardListView.as_view(), name="project_dashboard"),
    path('today/', todays_pick, name="project_today"),
] 