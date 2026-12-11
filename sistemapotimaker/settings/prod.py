import os

from .base import *  # noqa: F401,F403
from .base import LOGGING, MIDDLEWARE, lista_do_ambiente

DEBUG = False

DOMINIO = 'potimaker.cang.ifrn.edu.br'

ALLOWED_HOSTS = lista_do_ambiente('DJANGO_ALLOWED_HOSTS') or [DOMINIO]
CSRF_TRUSTED_ORIGINS = lista_do_ambiente('DJANGO_CSRF_TRUSTED_ORIGINS') or [f'https://{DOMINIO}']

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.environ.get('DB_NAME', ''),
        'USER': os.environ.get('DB_USER', ''),
        'PASSWORD': os.environ.get('DB_PASSWORD', ''),
        'HOST': os.environ.get('DB_HOST', 'localhost'),
        'PORT': os.environ.get('DB_PORT', '3306'),
        'OPTIONS': {'charset': 'utf8mb4', 'init_command': "SET sql_mode='STRICT_TRANS_TABLES'"},
    }
}

CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.db.DatabaseCache',
        'LOCATION': 'cache_potimaker',
    }
}

MIDDLEWARE = list(MIDDLEWARE)
MIDDLEWARE.insert(
    MIDDLEWARE.index('django.middleware.security.SecurityMiddleware') + 1,
    'whitenoise.middleware.WhiteNoiseMiddleware',
)
STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'whitenoise.storage.CompressedStaticFilesStorage'},
}

SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_SSL_REDIRECT = os.environ.get('DJANGO_SSL_REDIRECT', 'True') == 'True'
SECURE_HSTS_SECONDS = int(os.environ.get('DJANGO_HSTS_SECONDS', '0'))
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

LOGGING = {
    **LOGGING,
    'handlers': {
        **LOGGING['handlers'],
        'console': {'class': 'logging.StreamHandler', 'formatter': 'simples'},
    },
    'loggers': {
        'potimaker': {'handlers': ['arquivo', 'console'], 'level': 'INFO'},
        'django': {'handlers': ['console'], 'level': 'ERROR'},
    },
}
