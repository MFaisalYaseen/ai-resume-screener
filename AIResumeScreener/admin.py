from .models import *
from django.contrib import admin


class ResumeScreeningAdmin(admin.ModelAdmin):
    list_display = fields = (
        "id", "candidate_name", "email", "job_title",
        "match_score", "status", "CreatedBy", "ModifiedBy",
        "CreatedDate", "ModifiedDate", "Deleted"
    )
    list_filter  = ("status", "job_title", "Deleted")
    search_fields = ("candidate_name", "email", "job_title")

    def get_readonly_fields(self, request, obj=None):
        readonly_fields = super().get_readonly_fields(request, obj)
        readonly_fields += ("id", "CreatedBy", "ModifiedBy", "CreatedDate", "ModifiedDate")
        return readonly_fields

    def save_model(self, request, obj, form, change):
        if not change:
            obj.CreatedBy = request.user.id
            obj.ModifiedBy = request.user.id
        super().save_model(request, obj, form, change)


class JobDescriptionAdmin(admin.ModelAdmin):
    list_display  = fields = (
        "id", "title", "experience_years",
        "CreatedBy", "CreatedDate", "Deleted"
    )
    list_filter   = ("Deleted",)
    search_fields = ("title",)

    def get_readonly_fields(self, request, obj=None):
        readonly_fields = super().get_readonly_fields(request, obj)
        readonly_fields += ("id", "CreatedBy", "ModifiedBy", "CreatedDate", "ModifiedDate")
        return readonly_fields

    def save_model(self, request, obj, form, change):
        if not change:
            obj.CreatedBy = request.user.id
            obj.ModifiedBy = request.user.id
        super().save_model(request, obj, form, change)


admin.site.register(ResumeScreening, ResumeScreeningAdmin)
admin.site.register(JobDescription,  JobDescriptionAdmin)
