from flask import Blueprint, render_template
from app.models import Plant, Zone, Announcement
from app import db

public = Blueprint('public', __name__)

@public.route('/welcome')
def landing():
    """Public-facing landing page — no login required."""
    growing_count = Plant.query.filter_by(status='growing').count()
    zone_count = Zone.query.count()
    recent_announcements = Announcement.query.filter_by(is_pinned=True).order_by(
        Announcement.created_at.desc()
    ).limit(3).all()

    return render_template('public/landing.html',
                           growing_count=growing_count,
                           zone_count=zone_count,
                           announcements=recent_announcements)
