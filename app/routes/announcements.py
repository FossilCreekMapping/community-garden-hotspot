from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import Announcement
from app import db

announcements = Blueprint('announcements', __name__, url_prefix='/community')

@announcements.route('/')
@login_required
def index():
    posts = Announcement.query.order_by(
        Announcement.is_pinned.desc(), 
        Announcement.created_at.desc()
    ).all()
    return render_template('announcements/index.html', announcements=posts)

@announcements.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if current_user.role != 'admin':
        flash('Admins only', 'danger')
        return redirect(url_for('announcements.index'))

    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        is_pinned = 'is_pinned' in request.form
        
        new_post = Announcement(
            title=title, content=content, 
            is_pinned=is_pinned, author_id=current_user.id
        )
        db.session.add(new_post)
        db.session.commit()
        flash('Announcement posted.', 'success')
        return redirect(url_for('announcements.index'))
        
    return render_template('announcements/create.html')
