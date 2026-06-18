from .views import *
from django.urls import re_path

urlpatterns = [
    # Resume Screening
    re_path(r'^screenresume$',          ResumeScreenView.as_view()),          # POST       - single upload & screen
    re_path(r'^bulkscreenresume$',      BulkResumeScreenView.as_view()),      # POST       - bulk upload & screen
    re_path(r'^screenings$',            ResumeScreenListView.as_view()),       # GET        - list all
    re_path(r'^screening/(?P<id>\d+)$', ResumeScreenDetailView.as_view()),    # GET/DELETE - single record
    re_path(r'^screeningsexport$',      ResumeScreeningExportCSVView.as_view()), # GET     - download CSV

    # Job Descriptions
    re_path(r'^jobdescriptions$',       JobDescriptionView.as_view()),         # GET/POST   - job descriptions

    # Dashboard
    re_path(r'^dashboardstats$',        DashboardStatsView.as_view()),         # GET        - summary stats
]