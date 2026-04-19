from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import WorkLog
from app import db
from datetime import datetime

work_logs = Blueprint('work_logs', __name__, url_prefix='/work-logs')

@work_logs.route('/')
@login_required
def index():
    logs = WorkLog.query.order_by(WorkLog.date.desc()).all()
    return render_template('work_logs/index.html', logs=logs)

@work_logs.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if request.method == 'POST':
        date_str = request.form.get('date')
        hours = request.form.get('hours')
        description = request.form.get('description')
        
        try:
            date = datetime.strptime(date_str, '%Y-%m-%d').date()
            hours_float = float(hours)
        except ValueError:
            flash('Invalid date or hours.', 'danger')
            return redirect(url_for('work_logs.create'))

        new_log = WorkLog(
            user_id=current_user.id,
            date=date,
            hours=hours_float,
            description=description
        )
        db.session.add(new_log)
        db.session.commit()

        # Check and award badges after logging work
        _check_badges(current_user)

        flash('Work log saved successfully!', 'success')
        return redirect(url_for('work_logs.index'))
        
    return render_template('work_logs/create.html')

@work_logs.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    log = db.session.get(WorkLog, id)
    if not log:
        flash('Log not found', 'danger')
        return redirect(url_for('work_logs.index'))
    if log.user_id != current_user.id and current_user.role != 'admin':
        flash('Not authorized', 'danger')
        return redirect(url_for('work_logs.index'))
    db.session.delete(log)
    db.session.commit()
    flash('Work log deleted.', 'success')
    return redirect(url_for('work_logs.index'))


def _check_badges(user):
    """Check and award badges based on user activity."""
    from app.models import UserBadge
    from sqlalchemy import func

    existing = {b.badge_name for b in user.badges.all()}

    total_hours = db.session.query(func.sum(WorkLog.hours)).filter_by(user_id=user.id).scalar() or 0

    badge_defs = [
        ('first_log', total_hours > 0, '🌱', 'First Sprout', 'Logged your first work session'),
        ('ten_hours', total_hours >= 10, '💪', '10-Hour Club', 'Contributed 10+ hours to the garden'),
        ('fifty_hours', total_hours >= 50, '🌟', 'Garden Star', 'Contributed 50+ hours to the garden'),
        ('hundred_hours', total_hours >= 100, '🏆', 'Garden Champion', 'Contributed 100+ hours to the garden'),
    ]

    for name, condition, icon, display_name, description in badge_defs:
        if name not in existing and condition:
            badge = UserBadge(
                user_id=user.id,
                badge_name=name,
                badge_icon=icon,
                description=f'{display_name}: {description}'
            )
            db.session.add(badge)

    db.session.commit()
