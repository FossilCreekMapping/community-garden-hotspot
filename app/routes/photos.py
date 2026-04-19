import os
import uuid
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from app.models import GardenPhoto, Zone
from app import db
from werkzeug.utils import secure_filename

photos = Blueprint('photos', __name__, url_prefix='/photos')

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@photos.route('/')
@login_required
def index():
    zone_filter = request.args.get('zone', type=int)
    query = GardenPhoto.query.order_by(GardenPhoto.created_at.desc())
    if zone_filter:
        query = query.filter_by(zone_id=zone_filter)
    all_photos = query.all()
    zones = Zone.query.all()
    return render_template('photos/index.html', photos=all_photos, zones=zones, zone_filter=zone_filter)

@photos.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    zones = Zone.query.all()
    if request.method == 'POST':
        if 'photo' not in request.files:
            flash('No file selected', 'danger')
            return redirect(url_for('photos.upload'))

        file = request.files['photo']
        if file.filename == '':
            flash('No file selected', 'danger')
            return redirect(url_for('photos.upload'))

        if file and allowed_file(file.filename):
            # Generate unique filename
            ext = file.filename.rsplit('.', 1)[1].lower()
            filename = f"{uuid.uuid4().hex}.{ext}"
            filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            zone_id = request.form.get('zone_id', type=int) or None
            caption = request.form.get('caption', '')

            photo = GardenPhoto(
                filename=filename,
                caption=caption,
                zone_id=zone_id,
                uploaded_by=current_user.id
            )
            db.session.add(photo)
            db.session.commit()
            flash('Photo uploaded!', 'success')
            return redirect(url_for('photos.index'))
        else:
            flash('File type not allowed. Use PNG, JPG, GIF, or WebP.', 'danger')
            return redirect(url_for('photos.upload'))

    return render_template('photos/upload.html', zones=zones)

@photos.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    photo = db.session.get(GardenPhoto, id)
    if not photo:
        flash('Photo not found', 'danger')
        return redirect(url_for('photos.index'))
    if photo.uploaded_by != current_user.id and current_user.role != 'admin':
        flash('Not authorized', 'danger')
        return redirect(url_for('photos.index'))
    # Delete file
    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], photo.filename)
    if os.path.exists(filepath):
        os.remove(filepath)
    db.session.delete(photo)
    db.session.commit()
    flash('Photo deleted.', 'success')
    return redirect(url_for('photos.index'))
