from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import InventoryItem
from app import db

inventory = Blueprint('inventory', __name__, url_prefix='/inventory')

@inventory.route('/')
@login_required
def index():
    items = InventoryItem.query.all()
    return render_template('inventory/index.html', items=items)

@inventory.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if request.method == 'POST':
        item_name = request.form.get('item_name')
        quantity = request.form.get('quantity', 0, type=int)
        condition = request.form.get('condition')
        location = request.form.get('location')
        notes = request.form.get('notes')
        
        new_item = InventoryItem(
            item_name=item_name, quantity=quantity, 
            condition=condition, location=location, notes=notes
        )
        db.session.add(new_item)
        db.session.commit()
        flash('Inventory item added.', 'success')
        return redirect(url_for('inventory.index'))
        
    return render_template('inventory/create.html')

@inventory.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    item = db.session.get(InventoryItem, id)
    if not item:
        flash('Item not found', 'danger')
        return redirect(url_for('inventory.index'))
    if request.method == 'POST':
        item.item_name = request.form.get('item_name')
        item.quantity = request.form.get('quantity', 0, type=int)
        item.condition = request.form.get('condition')
        item.location = request.form.get('location')
        item.notes = request.form.get('notes')
        db.session.commit()
        flash('Item updated.', 'success')
        return redirect(url_for('inventory.index'))
    return render_template('inventory/edit.html', item=item)

@inventory.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    item = db.session.get(InventoryItem, id)
    if not item:
        flash('Item not found', 'danger')
        return redirect(url_for('inventory.index'))
    db.session.delete(item)
    db.session.commit()
    flash('Item removed.', 'success')
    return redirect(url_for('inventory.index'))
