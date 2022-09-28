import functools
from flask import abort, url_for, g, redirect

from .models import Permission
from app.main.views import current_user


def permission_required(permission):
    def decorator(f):
        @functools.wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.can(permission):
                abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return decorator

    def admin_required(f):
        return permission_required(Permission.ADMIN)(f)

