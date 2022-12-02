from flask import Blueprint

# Create Blueprint
main = Blueprint('main', __name__)

from . import views, errors
from ..models import Permission

# Add decorator to the main blueprint
@main.app_context_processor
def inject_permissions():
    return dict(Permission=Permission)
