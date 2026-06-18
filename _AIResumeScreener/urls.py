from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from rest_framework import permissions

schema_view = get_schema_view(
    openapi.Info(
        title="AI Resume Screener API",
        default_version='v1',
        description="AI-powered resume screening using GPT-4",
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)

urlpatterns = [
    path('admin/', admin.site.urls),

    # JWT Auth
    re_path(r'^api/token$',         TokenObtainPairView.as_view()),
    re_path(r'^api/token/refresh$', TokenRefreshView.as_view()),

    # Resume Screener APIs
    re_path(r'^api/resume/', include('AIResumeScreener.urls')),

    # Swagger Docs
    re_path(r'^swagger/$', schema_view.with_ui('swagger', cache_timeout=0)),
    re_path(r'^redoc/$',   schema_view.with_ui('redoc',   cache_timeout=0)),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
