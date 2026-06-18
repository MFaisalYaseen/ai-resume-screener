"""
Django settings for AI Resume Screener project.
"""
import environ
import os
from pathlib import Path
from datetime import timedelta

# ─────────────────────────────────────────────
#  Environment
# ─────────────────────────────────────────────
env = environ.Env(DEBUG=(bool, False))

BASE_DIR = Path(__file__).resolve().parent.parent
environ.Env.read_env(BASE_DIR / '.env')

USE_TZ = False

# ─────────────────────────────────────────────
#  OpenAI
# ─────────────────────────────────────────────
OPENAI_API_KEY = env('OPENAI_API_KEY')

# ─────────────────────────────────────────────
#  Security
# ─────────────────────────────────────────────
SECRET_KEY   = env('SECRET_KEY')
DEBUG        = env('DEBUG', default=False)
ALLOWED_HOSTS = ['*']

# ─────────────────────────────────────────────
#  CORS / CSRF
# ─────────────────────────────────────────────
CORS_ORIGIN_ALLOW_ALL = False
CORS_ORIGIN_WHITELIST = [
    'http://localhost:8000',
    'http://127.0.0.1:8000',
]
CSRF_TRUSTED_ORIGINS = [
    'http://localhost:8000',
    'http://127.0.0.1:8000',
]

# ─────────────────────────────────────────────
#  Installed Apps
# ─────────────────────────────────────────────
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'corsheaders',
    'rest_framework',
    'rest_framework.authtoken',
    'rest_framework_simplejwt',
    'rest_framework_simplejwt.token_blacklist',
    'drf_yasg',
    'AIResumeScreener',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = '_AIResumeScreener.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'templates')],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = '_AIResumeScreener.wsgi.application'

# ─────────────────────────────────────────────
#  Database — SQL Server (same as your project)
# ─────────────────────────────────────────────
# DATABASES = {
#     'default': {
#         'ENGINE':   'mssql',
#         'NAME':     env('DB_NAME',     default='AIResumeDB'),
#         'USER':     env('DB_USER',     default=''),
#         'PASSWORD': env('DB_PASSWORD', default=''),
#         'HOST':     env('DB_HOST',     default='localhost'),
#         'PORT':     env('DB_PORT',     default='1433'),
#         'OPTIONS': {
#             'driver':       'ODBC Driver 17 for SQL Server',
#             'trusted_connection': env('DB_TRUSTED', default='yes'),
#             'extra_params': 'TrustServerCertificate=yes;Encrypt=no;',
#         },
#     }
# }


DATABASES = {
    'default': {
        'ENGINE': 'mssql',
        'NAME': 'AIResumeDB',
        'HOST': r'(localdb)\MSSQLLocalDB',
        'USER': '',
        'PASSWORD': '',
        'PORT': '',
        'OPTIONS': {
            'driver': 'ODBC Driver 17 for SQL Server',
            'trusted_connection': 'yes',
            'extra_params': 'TrustServerCertificate=yes;Encrypt=no;',
        },
    }
}
# ─────────────────────────────────────────────
#  Media Files (resume uploads)
# ─────────────────────────────────────────────
MEDIA_URL  = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# ─────────────────────────────────────────────
#  Static Files
# ─────────────────────────────────────────────
STATIC_URL  = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'static')

# ─────────────────────────────────────────────
#  REST Framework
# ─────────────────────────────────────────────
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
    'DATETIME_FORMAT': '%Y-%m-%dT%H:%M:%S',
}

# ─────────────────────────────────────────────
#  JWT
# ─────────────────────────────────────────────
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME":  timedelta(hours=8),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=1),
    "AUTH_HEADER_TYPES":      ("Bearer",),
}

# ─────────────────────────────────────────────
#  Swagger
# ─────────────────────────────────────────────
SWAGGER_SETTINGS = {
    'SECURITY_DEFINITIONS': {
        'api_key': {
            'type': 'apiKey',
            'in':   'header',
            'name': 'Authorization'
        }
    },
}

# ─────────────────────────────────────────────
#  Password Validators
# ─────────────────────────────────────────────
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE     = 'UTC'
USE_I18N      = True

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


