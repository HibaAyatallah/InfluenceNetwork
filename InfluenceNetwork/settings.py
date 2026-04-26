"""
Django settings for InfluenceNetwork project.
...
"""
from pathlib import Path

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'votre-cle-secrete-django' # Remplacez par votre clé réelle

# SECURITY WARNING: don't run with debug turned off in production!
DEBUG = True

ALLOWED_HOSTS = []

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'analysis', # <-- VOTRE APPLICATION
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'InfluenceNetwork.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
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

WSGI_APPLICATION = 'InfluenceNetwork.wsgi.application'

# Database (utilisée par Django pour les sessions/users)
# Neo4j est configuré ci-dessous.
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Password validation
# https://docs.djangoproject.com/en/5.2/ref/settings/#auth-password-validators
AUTH_PASSWORD_VALIDATORS = [
    # ... (les validateurs par défaut)
]

# Internationalization
LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = 'Europe/Paris'
USE_I18N = True
USE_TZ = True


# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']

# Media files (User uploaded or downloaded content)
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# =======================================================
# CONFIGURATION NEO4J (NEOMODEL)
# =======================================================

# CORRECTION AuthError et MissingDatabaseError
# Use a standard bolt URL (username:password@host:port). Specify database separately.
# Ensure these credentials match your Neo4j instance (test with neo4j browser or cypher-shell).
NEOMODEL_NEO4J_BOLT_URL = 'bolt://neo4j:manal123@localhost:7687'
# Explicit database name (default Neo4j DB is usually 'neo4j')
NEOMODEL_NEO4J_DATABASE = 'network'

NEOMODEL_FORCE_TIMEZONE = False # Ou True si vous voulez des dates avec TZ
# NEOMODEL_CARDINALITY_CHECK = False # Utile pour le développement

# =======================================================
# RAPIDAPI INSTAGRAM CONFIGURATION
# =======================================================
# Get your key at: https://rapidapi.com/arraybobo/api/instagram-data1
RAPIDAPI_KEY = '9f04a57f18msh9079185da57c5fap1b1820jsn67f35a3e2fe6'
RAPIDAPI_HOST = 'instagram-data1.p.rapidapi.com'
INSTAGRAM_API_TIMEOUT = 10  # seconds
INSTALOADER_USER = "proj.et789"

# =======================================================
# AUTHENTICATION SETTINGS
# =======================================================
LOGIN_URL = '/accounts/login/'
LOGIN_REDIRECT_URL = '/analysis/'
LOGOUT_REDIRECT_URL = '/accounts/login/'