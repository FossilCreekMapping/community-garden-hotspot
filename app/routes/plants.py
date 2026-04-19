from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import Plant, Zone
from app import db
from datetime import datetime

plants = Blueprint('plants', __name__, url_prefix='/plants')

@plants.route('/')
@login_required
def index():
    all_plants = Plant.query.all()
    return render_template('plants/index.html', plants=all_plants)

@plants.route('/add', methods=['GET', 'POST'])
@login_required
def create():
    if current_user.role != 'admin':
        flash('Admin layout action only', 'danger')
        return redirect(url_for('plants.index'))

    zones = Zone.query.all()
    if request.method == 'POST':
        name = request.form.get('name')
        species = request.form.get('species')
        zone_id = request.form.get('zone_id')
        date_planted_str = request.form.get('date_planted')
        notes = request.form.get('notes')
        
        date_planted = datetime.strptime(date_planted_str, '%Y-%m-%d').date() if date_planted_str else None
        
        new_plant = Plant(
            name=name, species=species, zone_id=zone_id, 
            date_planted=date_planted, notes=notes
        )
        db.session.add(new_plant)
        db.session.commit()
        flash('Plant added successfully!', 'success')
        return redirect(url_for('plants.index'))
        
    return render_template('plants/create.html', zones=zones)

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
