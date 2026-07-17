"""
Development-specific settings.
DEBUG enabled, console email backend, verbose logging.
"""

from .base import *  # noqa: F401, F403

DEBUG = True

# Show all hosts in development
ALLOWED_HOSTS = ['*']

# Console email backend — prints emails to terminal
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# Verbose logging for development
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '[{asctime}] {levelname} {name}: {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
    'loggers': {
        'apps': {
            'handlers': ['console'],
            'level': 'DEBUG',
            'propagate': False,
        },
    },
}
