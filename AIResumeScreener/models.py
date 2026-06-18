from django.db import models


class ResumeScreening(models.Model):
    id = models.AutoField(primary_key=True)
    candidate_name  = models.CharField(max_length=300, null=True, blank=True)
    email           = models.CharField(max_length=300, null=True, blank=True)
    job_title       = models.CharField(max_length=300, null=True, blank=True)
    resume_file     = models.FileField(upload_to='resumes/', null=True, blank=True)
    resume_text     = models.TextField(null=True, blank=True)               # extracted raw text
    job_description = models.TextField(null=True, blank=True)               # job desc provided by user
    ai_analysis     = models.JSONField(null=True, blank=True)               # full GPT response JSON
    match_score     = models.IntegerField(null=True, blank=True)            # 0-100
    status          = models.CharField(max_length=50, null=True, blank=True, default='Pending')  # Pending, Screened, Rejected
    Comments        = models.CharField(max_length=2000, null=True, blank=True)
    CreatedBy       = models.IntegerField(default=0, null=True, blank=True)
    ModifiedBy      = models.IntegerField(default=0, null=True, blank=True)
    CreatedDate     = models.DateTimeField(auto_now_add=True)
    ModifiedDate    = models.DateTimeField(auto_now=True)
    Deleted         = models.BooleanField(default=False, null=True, blank=True)

    def __str__(self):
        name = self.candidate_name if self.candidate_name else "NA"
        score = self.match_score if self.match_score is not None else "0"
        return f"{self.id}-{name}-Score:{score}"

    class Meta:
        db_table = 'AIResume_Screening'


class JobDescription(models.Model):
    id              = models.AutoField(primary_key=True)
    title           = models.CharField(max_length=300, null=True, blank=True)
    description     = models.TextField(null=True, blank=True)
    required_skills = models.TextField(null=True, blank=True)              # comma separated
    experience_years= models.IntegerField(null=True, blank=True)
    Comments        = models.CharField(max_length=2000, null=True, blank=True)
    CreatedBy       = models.IntegerField(default=0, null=True, blank=True)
    ModifiedBy      = models.IntegerField(default=0, null=True, blank=True)
    CreatedDate     = models.DateTimeField(auto_now_add=True)
    ModifiedDate    = models.DateTimeField(auto_now=True)
    Deleted         = models.BooleanField(default=False, null=True, blank=True)

    def __str__(self):
        title = self.title if self.title else "NA"
        return f"{self.id}-{title}"

    class Meta:
        db_table = 'AIResume_JobDescription'
