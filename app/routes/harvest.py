from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import HarvestLog, Plant
from app import db
from sqlalchemy import func
from datetime import datetime

harvest = Blueprint('harvest', __name__, url_prefix='/harvest')

@harvest.route('/')
@login_required
def index():
    logs = HarvestLog.query.order_by(HarvestLog.date.desc()).all()
    total_lbs = db.session.query(func.sum(HarvestLog.quantity_lbs)).scalar() or 0
    total_donated = db.session.query(func.sum(HarvestLog.quantity_lbs)).filter_by(destination='food_bank').scalar() or 0

    # Stats by destination
    dest_stats = db.session.query(
        HarvestLog.destination, func.sum(HarvestLog.quantity_lbs)
    ).group_by(HarvestLog.destination).all()

    return render_template('harvest/index.html', logs=logs, total_lbs=total_lbs,
                           total_donated=total_donated, dest_stats=dest_stats)

@harvest.route('/log', methods=['GET', 'POST'])
@login_required
def create():
    plants = Plant.query.filter_by(status='growing').all()
    if request.method == 'POST':
        plant_id = request.form.get('plant_id', type=int)
        date_str = request.form.get('date')
        quantity = request.form.get('quantity_lbs', type=float)
        destination = request.form.get('destination')
        notes = request.form.get('notes')

        try:
            date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            flash('Invalid date.', 'danger')
            return redirect(url_for('harvest.create'))

        log = HarvestLog(
            plant_id=plant_id,
            harvested_by=current_user.id,
            date=date,
            quantity_lbs=quantity,
            destination=destination,
            notes=notes
        )
        db.session.add(log)
        db.session.commit()

        # Check for harvest badge
        _check_harvest_badges(current_user)

        flash('Harvest logged!', 'success')
        return redirect(url_for('harvest.index'))

    return render_template('harvest/create.html', plants=plants)

@harvest.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    log = db.session.get(HarvestLog, id)
    if not log:
        flash('Log not found', 'danger')
        return redirect(url_for('harvest.index'))
    if log.harvested_by != current_user.id and current_user.role != 'admin':
        flash('Not authorized', 'danger')
        return redirect(url_for('harvest.index'))
    db.session.delete(log)
    db.session.commit()
    flash('Harvest log deleted.', 'success')
    return redirect(url_for('harvest.index'))


def _check_harvest_badges(user):
    from app.models import UserBadge
    existing = {b.badge_name for b in user.badges.all()}

    harvest_count = HarvestLog.query.filter_by(harvested_by=user.id).count()
    total_lbs = db.session.query(func.sum(HarvestLog.quantity_lbs)).filter_by(harvested_by=user.id).scalar() or 0

    badges = [
        ('first_harvest', harvest_count >= 1, '🌻', 'First Harvest: Logged your first harvest'),
        ('big_haul', total_lbs >= 50, '🥕', 'Big Haul: Harvested 50+ lbs total'),
    ]

    for name, condition, icon, desc in badges:
        if name not in existing and condition:
            db.session.add(UserBadge(user_id=user.id, badge_name=name, badge_icon=icon, description=desc))
    db.session.commit()
