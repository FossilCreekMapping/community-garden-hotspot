from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import Zone
from app import db

zones = Blueprint('zones', __name__, url_prefix='/zones')

@zones.route('/')
@login_required
def index():
    all_zones = Zone.query.all()
    return render_template('zones/index.html', zones=all_zones)

@zones.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if current_user.role != 'admin':
        flash('Admin action only', 'danger')
        return redirect(url_for('zones.index'))

    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        
        if Zone.query.filter_by(name=name).first():
            flash('Zone name already exists', 'warning')
            return redirect(url_for('zones.create'))
            
        new_zone = Zone(name=name, description=description)
        db.session.add(new_zone)
        db.session.commit()
        flash('Zone created successfully!', 'success')
        return redirect(url_for('zones.index'))
        
    return render_template('zones/create.html')

@zones.route('/<int:id>')
@login_required
def detail(id):
    zone = db.session.get(Zone, id)
    if not zone:
        flash('Zone not found', 'danger')
        return redirect(url_for('zones.index'))
    return render_template('zones/detail.html', zone=zone)

@zones.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    if current_user.role != 'admin':
        flash('Admin action only', 'danger')
        return redirect(url_for('zones.index'))
    zone = db.session.get(Zone, id)
    if not zone:
        flash('Zone not found', 'danger')
        return redirect(url_for('zones.index'))
    if request.method == 'POST':
        zone.name = request.form.get('name')
        zone.description = request.form.get('description')
        db.session.commit()
        flash('Zone updated successfully!', 'success')
        return redirect(url_for('zones.detail', id=zone.id))
    return render_template('zones/edit.html', zone=zone)

@zones.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    if current_user.role != 'admin':
        flash('Admin action only', 'danger')
        return redirect(url_for('zones.index'))
    zone = db.session.get(Zone, id)
    if not zone:
        flash('Zone not found', 'danger')
        return redirect(url_for('zones.index'))
    db.session.delete(zone)
    db.session.commit()
    flash('Zone deleted.', 'success')
    return redirect(url_for('zones.index'))
