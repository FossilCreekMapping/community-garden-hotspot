from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import Plant, Zone
from app import db
from datetime import datetime

plants = Blueprint('plants', __name__, url_prefix='/plants')

@plants.route('/')
@login_required
def index():
    # Filtering
    status_filter = request.args.get('status', '')
    zone_filter = request.args.get('zone', '', type=int) if request.args.get('zone') else None
    search = request.args.get('search', '')

    query = Plant.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    if zone_filter:
        query = query.filter_by(zone_id=zone_filter)
    if search:
        query = query.filter(Plant.name.ilike(f'%{search}%'))

    all_plants = query.all()
    all_zones = Zone.query.all()
    return render_template('plants/index.html', plants=all_plants, zones=all_zones,
                           status_filter=status_filter, zone_filter=zone_filter, search=search)

@plants.route('/add', methods=['GET', 'POST'])
@login_required
def create():
    if current_user.role != 'admin':
        flash('Admin action only', 'danger')
        return redirect(url_for('plants.index'))

    zones = Zone.query.all()
    if request.method == 'POST':
        name = request.form.get('name')
        species = request.form.get('species')
        zone_id = request.form.get('zone_id')
        date_planted_str = request.form.get('date_planted')
        expected_harvest_str = request.form.get('expected_harvest_date')
        days_to_maturity = request.form.get('days_to_maturity', type=int)
        notes = request.form.get('notes')
        
        date_planted = datetime.strptime(date_planted_str, '%Y-%m-%d').date() if date_planted_str else None
        expected_harvest = datetime.strptime(expected_harvest_str, '%Y-%m-%d').date() if expected_harvest_str else None
        
        new_plant = Plant(
            name=name, species=species, zone_id=zone_id, 
            date_planted=date_planted, expected_harvest_date=expected_harvest,
            days_to_maturity=days_to_maturity, notes=notes
        )
        db.session.add(new_plant)
        db.session.commit()
        flash('Plant added successfully!', 'success')
        return redirect(url_for('plants.index'))
        
    return render_template('plants/create.html', zones=zones)

@plants.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    plant = db.session.get(Plant, id)
    if not plant:
        flash('Plant not found', 'danger')
        return redirect(url_for('plants.index'))
    zones = Zone.query.all()
    if request.method == 'POST':
        plant.name = request.form.get('name')
        plant.species = request.form.get('species')
        plant.zone_id = request.form.get('zone_id')
        plant.notes = request.form.get('notes')
        date_planted_str = request.form.get('date_planted')
        expected_harvest_str = request.form.get('expected_harvest_date')
        plant.days_to_maturity = request.form.get('days_to_maturity', type=int)
        plant.date_planted = datetime.strptime(date_planted_str, '%Y-%m-%d').date() if date_planted_str else None
        plant.expected_harvest_date = datetime.strptime(expected_harvest_str, '%Y-%m-%d').date() if expected_harvest_str else None
        db.session.commit()
        flash('Plant updated!', 'success')
        return redirect(url_for('plants.index'))
    return render_template('plants/edit.html', plant=plant, zones=zones)

@plants.route('/<int:id>/update_status', methods=['POST'])
@login_required
def update_status(id):
    plant = db.session.get(Plant, id)
    if plant:
        new_status = request.form.get('status')
        plant.status = new_status
        db.session.commit()
        flash('Plant status updated.', 'success')
    return redirect(url_for('plants.index'))

@plants.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    if current_user.role != 'admin':
        flash('Admin action only', 'danger')
        return redirect(url_for('plants.index'))
    plant = db.session.get(Plant, id)
    if not plant:
        flash('Plant not found', 'danger')
        return redirect(url_for('plants.index'))
    db.session.delete(plant)
    db.session.commit()
    flash('Plant removed.', 'success')
    return redirect(url_for('plants.index'))
