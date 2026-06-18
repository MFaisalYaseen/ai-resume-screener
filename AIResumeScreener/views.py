from django.shortcuts import render
from .models import *
from .serializers import *
from .functions import screen_resume
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.exceptions import ValidationError
from django.http import HttpResponse
from django.db.models import Avg, Count
import csv


AUTH_CLASSES = [JWTAuthentication]


# ─────────────────────────────────────────────
#  Upload Resume + Screen
# ─────────────────────────────────────────────

class ResumeScreenView(GenericAPIView):
    """
    POST: Upload a resume PDF/DOCX + job description.
          AI analyzes and returns match score with detailed breakdown.
    """
    authentication_classes = AUTH_CLASSES
    permission_classes = [IsAuthenticated]
    serializer_class = ResumeUploadSerializer
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        try:
            uid = self.request.user.id
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)

            # Save initial record
            screening = serializer.save(
                CreatedBy=uid,
                ModifiedBy=uid,
                status='Pending',
                Deleted=False
            )

            # Run AI screening pipeline
            resume_text, analysis = screen_resume(screening)

            # Update record with AI results
            screening.resume_text  = resume_text
            screening.ai_analysis  = analysis
            screening.match_score  = analysis.get('match_score', 0)
            screening.status       = analysis.get('recommendation', 'Pending')
            screening.Comments     = analysis.get('recommendation_reason', '')
            screening.ModifiedBy   = uid
            screening.save()

            result_serializer = ResumeResultSerializer(screening)
            return Response({
                'msg': 'Resume screened successfully.',
                'data': result_serializer.data
            }, status=201)

        except ValidationError as e:
            return Response({'err': str(e.detail)}, status=400)
        except Exception as e:
            return Response({'err': f'Error in ResumeScreenView: {str(e)}'}, status=400)


# ─────────────────────────────────────────────
#  Bulk Resume Upload + Screen
# ─────────────────────────────────────────────

class BulkResumeScreenView(GenericAPIView):
    """
    POST: Upload multiple resumes at once for one job description.
          Returns ranked list sorted by match score (highest first).

    Body (multipart/form-data):
        resumes        : multiple files (PDF/DOCX)
        job_description: text
        job_title      : text
    """
    authentication_classes = AUTH_CLASSES
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        try:
            uid             = self.request.user.id
            files           = request.FILES.getlist('resumes')
            job_description = request.data.get('job_description', '')
            job_title       = request.data.get('job_title', '')

            if not files:
                return Response({'err': 'No resume files provided.'}, status=400)
            if not job_description:
                return Response({'err': 'job_description is required.'}, status=400)

            results   = []
            failed    = []

            for file in files:
                try:
                    # Create individual screening record
                    screening = ResumeScreening.objects.create(
                        candidate_name = file.name.replace('.pdf', '').replace('.docx', ''),
                        job_title      = job_title,
                        job_description= job_description,
                        resume_file    = file,
                        status         = 'Pending',
                        CreatedBy      = uid,
                        ModifiedBy     = uid,
                        Deleted        = False
                    )

                    # Run AI screening
                    resume_text, analysis = screen_resume(screening)

                    screening.resume_text = resume_text
                    screening.ai_analysis = analysis
                    screening.match_score = analysis.get('match_score', 0)
                    screening.status      = analysis.get('recommendation', 'Pending')
                    screening.Comments    = analysis.get('recommendation_reason', '')
                    screening.ModifiedBy  = uid
                    screening.save()

                    results.append({
                        'id'            : screening.id,
                        'candidate_name': screening.candidate_name,
                        'file_name'     : file.name,
                        'match_score'   : screening.match_score,
                        'status'        : screening.status,
                        'matched_skills': analysis.get('matched_skills', []),
                        'missing_skills': analysis.get('missing_skills', []),
                        'recommendation_reason': analysis.get('recommendation_reason', ''),
                    })

                except Exception as e:
                    failed.append({'file_name': file.name, 'err': str(e)})

            # Sort by match_score descending — ranked list
            results.sort(key=lambda x: x['match_score'], reverse=True)

            return Response({
                'msg'           : f'{len(results)} resume(s) screened successfully.',
                'total_uploaded': len(files),
                'total_screened': len(results),
                'total_failed'  : len(failed),
                'ranked_results': results,
                'failed'        : failed
            }, status=201)

        except Exception as e:
            return Response({'err': f'Error in BulkResumeScreenView: {str(e)}'}, status=400)


# ─────────────────────────────────────────────
#  Get All Screenings (List)
# ─────────────────────────────────────────────

class ResumeScreenListView(GenericAPIView):
    """
    GET: Fetch all screenings. Optional query params:
         ?status=Shortlist   filter by recommendation status
         ?job_title=Engineer filter by job title
    """
    authentication_classes = AUTH_CLASSES
    permission_classes = [IsAuthenticated]
    serializer_class = ResumeResultSerializer

    def get(self, request):
        try:
            queryset = ResumeScreening.objects.exclude(Deleted=True).order_by('-CreatedDate')

            # Optional filters
            status_filter    = request.query_params.get('status', None)
            job_title_filter = request.query_params.get('job_title', None)

            if status_filter:
                queryset = queryset.filter(status__iexact=status_filter)
            if job_title_filter:
                queryset = queryset.filter(job_title__icontains=job_title_filter)

            serializer = self.get_serializer(queryset, many=True)
            return Response({
                'count': queryset.count(),
                'data' : serializer.data
            }, status=200)

        except Exception as e:
            return Response({'err': f'Error in ResumeScreenListView: {str(e)}'}, status=400)


# ─────────────────────────────────────────────
#  Get Single Screening Detail
# ─────────────────────────────────────────────

class ResumeScreenDetailView(GenericAPIView):
    """
    GET:    Fetch single screening by ID.
    DELETE: Soft delete a screening record.
    """
    authentication_classes = AUTH_CLASSES
    permission_classes = [IsAuthenticated]
    serializer_class = ResumeResultSerializer

    def get(self, request, id):
        try:
            screening  = ResumeScreening.objects.exclude(Deleted=True).get(id=id)
            serializer = self.get_serializer(screening)
            return Response({'data': serializer.data}, status=200)
        except ResumeScreening.DoesNotExist:
            return Response({'err': 'Record not found.'}, status=404)
        except Exception as e:
            return Response({'err': f'Error in ResumeScreenDetailView get: {str(e)}'}, status=400)

    def delete(self, request, id):
        try:
            uid       = self.request.user.id
            screening = ResumeScreening.objects.exclude(Deleted=True).get(id=id)
            screening.Deleted    = True
            screening.ModifiedBy = uid
            screening.save()
            return Response({'msg': 'Record deleted successfully.'}, status=200)
        except ResumeScreening.DoesNotExist:
            return Response({'err': 'Record not found.'}, status=404)
        except Exception as e:
            return Response({'err': f'Error in ResumeScreenDetailView delete: {str(e)}'}, status=400)


# ─────────────────────────────────────────────
#  Job Description CRUD
# ─────────────────────────────────────────────

class JobDescriptionView(GenericAPIView):
    """
    GET:  List all saved job descriptions.
    POST: Create a new job description template.
    """
    authentication_classes = AUTH_CLASSES
    permission_classes = [IsAuthenticated]
    serializer_class = JobDescriptionSerializer

    def get(self, request):
        try:
            jobs       = JobDescription.objects.exclude(Deleted=True).order_by('-CreatedDate')
            serializer = self.get_serializer(jobs, many=True)
            return Response({'count': jobs.count(), 'data': serializer.data}, status=200)
        except Exception as e:
            return Response({'err': f'Error in JobDescriptionView get: {str(e)}'}, status=400)

    def post(self, request):
        try:
            uid        = self.request.user.id
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save(CreatedBy=uid, ModifiedBy=uid, Deleted=False)
            return Response({'msg': 'Job description saved.', 'data': serializer.data}, status=201)
        except ValidationError as e:
            return Response({'err': str(e.detail)}, status=400)
        except Exception as e:
            return Response({'err': f'Error in JobDescriptionView post: {str(e)}'}, status=400)


# ─────────────────────────────────────────────
#  CSV Export
# ─────────────────────────────────────────────

class ResumeScreeningExportCSVView(GenericAPIView):
    """
    GET: Download all screenings as CSV file.
         Optional filters: ?status=Shortlist  ?job_title=Engineer
    """
    authentication_classes = AUTH_CLASSES
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            queryset = ResumeScreening.objects.exclude(Deleted=True).order_by('-CreatedDate')

            status_filter    = request.query_params.get('status', None)
            job_title_filter = request.query_params.get('job_title', None)

            if status_filter:
                queryset = queryset.filter(status__iexact=status_filter)
            if job_title_filter:
                queryset = queryset.filter(job_title__icontains=job_title_filter)

            # Build CSV response
            response = HttpResponse(content_type='text/csv')
            response['Content-Disposition'] = 'attachment; filename="resume_screenings.csv"'

            writer = csv.writer(response)
            writer.writerow([
                'ID', 'Candidate Name', 'Email', 'Job Title',
                'Match Score', 'Status', 'Matched Skills',
                'Missing Skills', 'Experience Match',
                'Recommendation Reason', 'Created Date'
            ])

            for s in queryset:
                analysis       = s.ai_analysis or {}
                matched_skills = ', '.join(analysis.get('matched_skills', []))
                missing_skills = ', '.join(analysis.get('missing_skills', []))
                exp_match      = analysis.get('experience_match', '')

                writer.writerow([
                    s.id,
                    s.candidate_name,
                    s.email,
                    s.job_title,
                    s.match_score,
                    s.status,
                    matched_skills,
                    missing_skills,
                    exp_match,
                    s.Comments,
                    s.CreatedDate.strftime('%Y-%m-%d %H:%M') if s.CreatedDate else ''
                ])

            return response

        except Exception as e:
            return Response({'err': f'Error in ResumeScreeningExportCSVView: {str(e)}'}, status=400)


# ─────────────────────────────────────────────
#  Dashboard Stats
# ─────────────────────────────────────────────

class DashboardStatsView(GenericAPIView):
    """
    GET: Returns summary statistics for the dashboard.
         Total screened, shortlisted, average score, top missing skills.
    """
    authentication_classes = AUTH_CLASSES
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            base_qs = ResumeScreening.objects.exclude(Deleted=True)

            total_screened  = base_qs.count()
            total_shortlist = base_qs.filter(status__iexact='Shortlist').count()
            total_consider  = base_qs.filter(status__iexact='Consider').count()
            total_reject    = base_qs.filter(status__iexact='Reject').count()
            total_pending   = base_qs.filter(status__iexact='Pending').count()
            avg_score       = base_qs.exclude(match_score__isnull=True).aggregate(avg=Avg('match_score'))['avg']

            # Top missing skills — collect from all ai_analysis JSON fields
            missing_skills_count = {}
            for record in base_qs.exclude(ai_analysis__isnull=True):
                for skill in record.ai_analysis.get('missing_skills', []):
                    skill = skill.strip()
                    if skill:
                        missing_skills_count[skill] = missing_skills_count.get(skill, 0) + 1

            # Sort and take top 10
            top_missing_skills = sorted(
                [{'skill': k, 'count': v} for k, v in missing_skills_count.items()],
                key=lambda x: x['count'],
                reverse=True
            )[:10]

            # Top matched skills
            matched_skills_count = {}
            for record in base_qs.exclude(ai_analysis__isnull=True):
                for skill in record.ai_analysis.get('matched_skills', []):
                    skill = skill.strip()
                    if skill:
                        matched_skills_count[skill] = matched_skills_count.get(skill, 0) + 1

            top_matched_skills = sorted(
                [{'skill': k, 'count': v} for k, v in matched_skills_count.items()],
                key=lambda x: x['count'],
                reverse=True
            )[:10]

            return Response({
                'total_screened'    : total_screened,
                'total_shortlist'   : total_shortlist,
                'total_consider'    : total_consider,
                'total_reject'      : total_reject,
                'total_pending'     : total_pending,
                'average_score'     : round(avg_score, 1) if avg_score else 0,
                'top_missing_skills': top_missing_skills,
                'top_matched_skills': top_matched_skills,
            }, status=200)

        except Exception as e:
            return Response({'err': f'Error in DashboardStatsView: {str(e)}'}, status=400)