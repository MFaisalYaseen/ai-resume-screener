from rest_framework import serializers
from .models import *


class ResumeScreeningSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResumeScreening
        fields = (
            "id", "candidate_name", "email", "job_title",
            "resume_file", "job_description", "match_score",
            "status", "Comments", "CreatedBy", "ModifiedBy",
            "CreatedDate", "ModifiedDate"
        )


class ResumeUploadSerializer(serializers.ModelSerializer):
    """Used for uploading resume + job description"""
    class Meta:
        model = ResumeScreening
        fields = ("id", "candidate_name", "email", "job_title", "resume_file", "job_description")


class ResumeResultSerializer(serializers.ModelSerializer):
    """Used for returning AI analysis results"""
    class Meta:
        model = ResumeScreening
        fields = (
            "id", "candidate_name", "email", "job_title",
            "match_score", "status", "ai_analysis",
            "Comments", "CreatedDate"
        )


class JobDescriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobDescription
        fields = (
            "id", "title", "description", "required_skills",
            "experience_years", "Comments", "CreatedDate"
        )
