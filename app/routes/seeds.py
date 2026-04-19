from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import SeedListing
from app import db

seeds = Blueprint('seeds', __name__, url_prefix='/seeds')

@seeds.route('/')
@login_required
def index():
    status_filter = request.args.get('status', 'available')
    if status_filter:
        listings = SeedListing.query.filter_by(status=status_filter).order_by(SeedListing.created_at.desc()).all()
    else:
        listings = SeedListing.query.order_by(SeedListing.created_at.desc()).all()
    return render_template('seeds/index.html', listings=listings, status_filter=status_filter)

@seeds.route('/offer', methods=['GET', 'POST'])
@login_required
def create():
    if request.method == 'POST':
        variety = request.form.get('variety')
        description = request.form.get('description')
        quantity_available = request.form.get('quantity_available')

        listing = SeedListing(
            variety=variety,
            description=description,
            quantity_available=quantity_available,
            offered_by=current_user.id
        )
        db.session.add(listing)
        db.session.commit()
        flash('Seeds listed! Others can now claim them.', 'success')
        return redirect(url_for('seeds.index'))

    return render_template('seeds/create.html')

@seeds.route('/<int:id>/claim', methods=['POST'])
@login_required
def claim(id):
    listing = db.session.get(SeedListing, id)
    if not listing:
        flash('Listing not found', 'danger')
        return redirect(url_for('seeds.index'))
    if listing.status != 'available':
        flash('Seeds already claimed', 'warning')
        return redirect(url_for('seeds.index'))
    if listing.offered_by == current_user.id:
        flash("You can't claim your own seeds!", 'warning')
        return redirect(url_for('seeds.index'))

    listing.status = 'claimed'
    listing.claimed_by_id = current_user.id
    db.session.commit()
    flash(f'You claimed {listing.variety}! Contact the grower to arrange pickup.', 'success')
    return redirect(url_for('seeds.index'))

@seeds.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    listing = db.session.get(SeedListing, id)
    if not listing:
        flash('Listing not found', 'danger')
        return redirect(url_for('seeds.index'))
    if listing.offered_by != current_user.id and current_user.role != 'admin':
        flash('Not authorized', 'danger')
        return redirect(url_for('seeds.index'))
    db.session.delete(listing)
    db.session.commit()
    flash('Seed listing removed.', 'success')
    return redirect(url_for('seeds.index'))
