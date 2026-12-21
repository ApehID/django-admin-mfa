# Django Admin MFA

> [!NOTE]
> This project is currently in development.

Add multi-factor authentication to the admin panel.

```sh
pip install django-admin-mfa
# use django allauth
pip install django-admin-mfa[allauth]
# django mfa
pip install django-admin-mfa[mfa]
# two factor
pip install django-admin-mfa[2fa]
```

# Quickstart

```py
INSTALLED_APPS = [
    ...
    "admin_mfa", # before django admin
    "django.contrib.admin",
    ...
]
```
