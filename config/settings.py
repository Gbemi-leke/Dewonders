from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent

ON_VERCEL = bool(os.environ.get("VERCEL"))

# Debug is only ever on locally; Vercel is always production.
DEBUG = (not ON_VERCEL) and os.environ.get("DJANGO_DEBUG", "1") == "1"

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "dev-only-change-me-before-deploying" if DEBUG else "")
if not SECRET_KEY:
    raise RuntimeError("Set the DJANGO_SECRET_KEY environment variable.")

ALLOWED_HOSTS = [h.strip() for h in os.environ.get("DJANGO_ALLOWED_HOSTS", "127.0.0.1,localhost").split(",") if h.strip()]
if ON_VERCEL:
    ALLOWED_HOSTS += [".vercel.app"]
    CSRF_TRUSTED_ORIGINS = ["https://*.vercel.app"] + [
        f"https://{h.lstrip('.')}" for h in ALLOWED_HOSTS if "vercel.app" not in h and h not in ("127.0.0.1", "localhost")
    ]
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "core",
    "blog",
    "panel",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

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
                "core.context_processors.site_info",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# Postgres on Vercel (DATABASE_URL), SQLite locally. Vercel's filesystem is read-only, so SQLite can't be used there.
if os.environ.get("DATABASE_URL"):
    import urllib.parse
    _u = urllib.parse.urlparse(os.environ["DATABASE_URL"])
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": _u.path.lstrip("/"),
            "USER": urllib.parse.unquote(_u.username or ""),
            "PASSWORD": urllib.parse.unquote(_u.password or ""),
            "HOST": _u.hostname,
            "PORT": _u.port or 5432,
            "CONN_MAX_AGE": 0,
            "OPTIONS": {"sslmode": "require"},
        }
    }
else:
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

# Let staff sign in with either username or email
AUTHENTICATION_BACKENDS = [
    "panel.backends.EmailOrUsernameBackend",
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Africa/Lagos"
USE_I18N = True
USE_TZ = True

# Static files: everything editable lives in assets/ (css, js, img, fonts, ...)
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "assets"]
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024

# Uploaded images (blog covers, media library): Cloudinary in production, local folder otherwise.
_cld = os.environ.get("CLOUDINARY_URL", "").strip().strip("'\"")
if _cld.startswith("CLOUDINARY_URL="):          # whole "NAME=value" line pasted by mistake
    _cld = _cld.split("=", 1)[1].strip().strip("'\"")
if _cld.startswith("cloudinary://"):
    os.environ["CLOUDINARY_URL"] = _cld
    INSTALLED_APPS += ["cloudinary_storage", "cloudinary"]
    STORAGES = {
        "default": {"BACKEND": "cloudinary_storage.storage.MediaCloudinaryStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }
elif _cld:
    os.environ.pop("CLOUDINARY_URL", None)       # malformed: skip Cloudinary instead of crashing the build
    import sys
    print("WARNING: CLOUDINARY_URL must start with cloudinary:// - uploads disabled", file=sys.stderr)

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "panel:login"
LOGIN_REDIRECT_URL = "panel:dashboard"
LOGOUT_REDIRECT_URL = "panel:login"

# ---- Company details shown across the site (replace with real ones) ----
SITE_NAME = "De-Wonders Tech"
SITE_WHATSAPP = os.environ.get("SITE_WHATSAPP", "2348188408402")  # digits only, with country code
SITE_EMAIL = os.environ.get("SITE_EMAIL", "wonderstechofficial@gmail.com")
SITE_PHONE = os.environ.get("SITE_PHONE", "+234 818 840 8402")
SITE_LOCATION = os.environ.get("SITE_LOCATION", "2, Ibadan Street, Along Church Street, Alapere, Ketu, Lagos")

if not DEBUG:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
