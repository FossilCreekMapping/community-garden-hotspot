from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import Task, Plant, Announcement, WorkLog, HarvestLog, PestReport, WateringSchedule, WateringCheckIn, UserBadge, User
from app import db
from sqlalchemy import func
from datetime import date as date_type

main = Blueprint('main', __name__)

@main.route('/')
@login_required
def index():
    priority_map = {'urgent': 1, 'high': 2, 'medium': 3, 'low': 4}
    
    all_pending_tasks = Task.query.filter(Task.status.in_(['pending', 'in_progress'])).all()
    sorted_tasks = sorted(all_pending_tasks, key=lambda t: priority_map.get(t.priority.lower(), 5))[:5]
    
    recent_announcements = Announcement.query.order_by(
        Announcement.is_pinned.desc(), 
        Announcement.created_at.desc()
    ).limit(3).all()
    
    growing_plants = Plant.query.filter_by(status='growing').count()
    
    my_tasks = Task.query.filter(Task.assignees.any(id=current_user.id), Task.status.in_(['pending', 'in_progress'])).count()
    
    total_hours = db.session.query(func.sum(WorkLog.hours)).filter_by(user_id=current_user.id).scalar() or 0

    # Harvest stats
    total_harvest_lbs = db.session.query(func.sum(HarvestLog.quantity_lbs)).scalar() or 0
    total_donated_lbs = db.session.query(func.sum(HarvestLog.quantity_lbs)).filter_by(destination='food_bank').scalar() or 0

    # Active pest alerts
    active_pests = PestReport.query.filter_by(is_resolved=False).order_by(PestReport.severity.desc()).limit(3).all()

    # Today's watering status
    today = date_type.today()
    day_name = today.strftime('%A').lower()
    schedules = WateringSchedule.query.all()
    watering_needed = 0
    watering_done = 0
    for s in schedules:
        needs = False
        if s.frequency == 'daily':
            needs = True
        elif s.frequency == 'every_other_day':
            needs = True
        elif s.frequency == 'weekly' and s.assigned_day and s.assigned_day.lower() == day_name:
            needs = True
        if needs:
            watering_needed += 1
            if WateringCheckIn.query.filter_by(schedule_id=s.id, date=today).first():
                watering_done += 1

    # Leaderboard (top 5 by hours this month)
    leaderboard = db.session.query(
        User.username,
        func.sum(WorkLog.hours).label('total')
    ).join(WorkLog).group_by(User.id).order_by(func.sum(WorkLog.hours).desc()).limit(5).all()

    # User badges
    user_badges = current_user.badges.order_by(UserBadge.earned_at.desc()).all()

    return render_template('dashboard/index.html', 
                           tasks=sorted_tasks, 
                           announcements=recent_announcements,
                           growing_plants=growing_plants,
                           my_tasks=my_tasks,
                           total_hours=total_hours,
                           total_harvest_lbs=total_harvest_lbs,
                           total_donated_lbs=total_donated_lbs,
                           active_pests=active_pests,
                           watering_needed=watering_needed,
                           watering_done=watering_done,
                           leaderboard=leaderboard,
                           user_badges=user_badges)

@main.route('/profile')
@login_required
def profile():
    user_logs = current_user.work_logs.order_by(WorkLog.date.desc()).limit(10).all()
    total_hours = db.session.query(func.sum(WorkLog.hours)).filter_by(user_id=current_user.id).scalar() or 0
    user_badges = current_user.badges.order_by(UserBadge.earned_at.desc()).all()
    harvest_count = HarvestLog.query.filter_by(harvested_by=current_user.id).count()
    total_harvested = db.session.query(func.sum(HarvestLog.quantity_lbs)).filter_by(harvested_by=current_user.id).scalar() or 0
    return render_template('dashboard/profile.html', logs=user_logs, total_hours=total_hours,
                           badges=user_badges, harvest_count=harvest_count, total_harvested=total_harvested)
