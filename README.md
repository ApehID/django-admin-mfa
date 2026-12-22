# Django Admin MFA
![Static Badge](https://img.shields.io/badge/in-development-red)
[![GitHub repo](https://img.shields.io/badge/github-repo-blue?logo=github)](https://github.com/RaphaelApeh/django-admin-mfa)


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
