from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import Task, Plant, Announcement, WorkLog
from app import db
from sqlalchemy import func

main = Blueprint('main', __name__)

@main.route('/')
@login_required
def index():
    priority_map = {'urgent': 1, 'high': 2, 'medium': 3, 'low': 4}
    
    all_pending_tasks = Task.query.filter_by(status='pending').all()
    sorted_tasks = sorted(all_pending_tasks, key=lambda t: priority_map.get(t.priority.lower(), 5))[:5]
    
    recent_announcements = Announcement.query.order_by(
        Announcement.is_pinned.desc(), 
        Announcement.created_at.desc()
    ).limit(3).all()
    
    growing_plants = Plant.query.filter_by(status='growing').count()
    
    my_tasks = Task.query.filter(Task.assignees.any(id=current_user.id), Task.status=='pending').count()
    
    total_hours = db.session.query(func.sum(WorkLog.hours)).filter_by(user_id=current_user.id).scalar() or 0

    return render_template('dashboard/index.html', 
                           tasks=sorted_tasks, 
                           announcements=recent_announcements,
                           growing_plants=growing_plants,
                           my_tasks=my_tasks,
                           total_hours=total_hours)

@main.route('/profile')
@login_required
def profile():
    user_logs = current_user.work_logs.order_by(WorkLog.date.desc()).limit(10).all()
    total_hours = db.session.query(func.sum(WorkLog.hours)).filter_by(user_id=current_user.id).scalar() or 0
    return render_template('dashboard/profile.html', logs=user_logs, total_hours=total_hours)
