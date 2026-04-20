from flask import Blueprint, render_template
from flask_login import login_required

map_view = Blueprint('map_view', __name__, url_prefix='/map')

@map_view.route('/')
@login_required
def index():
    return render_template('map/index.html')
