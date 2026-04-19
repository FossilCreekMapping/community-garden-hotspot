from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import WateringSchedule, WateringCheckIn, Zone
from app import db
from datetime import date as date_type, datetime

watering = Blueprint('watering', __name__, url_prefix='/watering')

@watering.route('/')
@login_required
def index():
    schedules = WateringSchedule.query.all()
    today = date_type.today()
    day_name = today.strftime('%A').lower()

    # Build today's duties
    todays_duties = []
    for s in schedules:
        needs_water = False
        if s.frequency == 'daily':
            needs_water = True
        elif s.frequency == 'every_other_day':
            needs_water = True  # simplified
        elif s.frequency == 'weekly' and s.assigned_day and s.assigned_day.lower() == day_name:
            needs_water = True
        elif s.frequency == 'as_needed':
            needs_water = False

        already_done = WateringCheckIn.query.filter_by(schedule_id=s.id, date=today).first()
        todays_duties.append({
            'schedule': s,
            'needs_water': needs_water,
            'done': already_done,
            'done_by': already_done.user.username if already_done else None
        })

    return render_template('watering/index.html', duties=todays_duties, schedules=schedules, today=today)

@watering.route('/schedule/create', methods=['GET', 'POST'])
@login_required
def create_schedule():
    if current_user.role != 'admin':
        flash('Admin action only', 'danger')
        return redirect(url_for('watering.index'))

    zones = Zone.query.all()
    if request.method == 'POST':
        zone_id = request.form.get('zone_id', type=int)
        frequency = request.form.get('frequency')
        assigned_day = request.form.get('assigned_day') or None
        notes = request.form.get('notes')

        schedule = WateringSchedule(
            zone_id=zone_id, frequency=frequency,
            assigned_day=assigned_day, notes=notes
        )
        db.session.add(schedule)
        db.session.commit()
        flash('Watering schedule created!', 'success')
        return redirect(url_for('watering.index'))

    return render_template('watering/create_schedule.html', zones=zones)

@watering.route('/check-in/<int:schedule_id>', methods=['POST'])
@login_required
def check_in(schedule_id):
    schedule = db.session.get(WateringSchedule, schedule_id)
    if not schedule:
        flash('Schedule not found', 'danger')
        return redirect(url_for('watering.index'))

    today = date_type.today()
    existing = WateringCheckIn.query.filter_by(schedule_id=schedule_id, date=today).first()
    if existing:
        flash('Already checked in today!', 'warning')
        return redirect(url_for('watering.index'))

    check = WateringCheckIn(
        schedule_id=schedule_id,
        user_id=current_user.id,
        date=today
    )
    db.session.add(check)
    db.session.commit()
    flash(f'✅ Watered {schedule.zone.name}!', 'success')
    return redirect(url_for('watering.index'))

@watering.route('/schedule/<int:id>/delete', methods=['POST'])
@login_required
def delete_schedule(id):
    if current_user.role != 'admin':
        flash('Admin action only', 'danger')
        return redirect(url_for('watering.index'))
    schedule = db.session.get(WateringSchedule, id)
    if schedule:
        WateringCheckIn.query.filter_by(schedule_id=id).delete()
        db.session.delete(schedule)
        db.session.commit()
        flash('Schedule removed.', 'success')
    return redirect(url_for('watering.index'))
