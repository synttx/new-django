   

import os
from pathlib import Path

import environ

                                                                               
BASE_DIR = Path(__file__).resolve().parent.parent

                                                                               
env = environ.Env(
    DEBUG=(bool, True),
    SECRET_KEY=(str, "django-insecure-dev-only-key-change-in-production"),
    ALLOWED_HOSTS=(list, ["*"]),
)
environ.Env.read_env(os.path.join(BASE_DIR, ".env"))

SECRET_KEY = env("SECRET_KEY")
DEBUG = env("DEBUG")
ALLOWED_HOSTS = env("ALLOWED_HOSTS")

                                                                               
INSTALLED_APPS = [
                 
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
                
    "apps.accounts.apps.AccountsConfig",
    "apps.tags.apps.TagsConfig",
    "apps.forum.apps.ForumConfig",
    "apps.attachments.apps.AttachmentsConfig",
]

                                                                                
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
            
    "apps.accounts.middleware.LastActivityMiddleware",
]

                                                                               
ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

                                                                               
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                        
                "apps.tags.context_processors.popular_tags",
                "apps.tags.context_processors.categories_tree",
            ],
        },
    },
]

                                                                               
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

                                                                               
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "forum:post_list"
LOGOUT_REDIRECT_URL = "forum:post_list"

                                                                               
LANGUAGE_CODE = "uk"
TIME_ZONE = "Europe/Kyiv"
USE_I18N = True
USE_TZ = True

                                                                               
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

                                                                               
FILE_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024         
DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024

                                                                               
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

                                                                               
FORUM_POSTS_PER_PAGE = 20
FORUM_ANSWERS_PER_PAGE = 30
FORUM_MAX_TAGS_PER_POST = 5
FORUM_ATTACHMENT_MAX_SIZE = 5 * 1024 * 1024        
FORUM_ALLOWED_EXTENSIONS = [
    ".jpg", ".jpeg", ".png", ".gif", ".webp",
    ".pdf", ".txt", ".md",
    ".py", ".js", ".html", ".css", ".json", ".xml",
    ".zip", ".tar", ".gz",
]
