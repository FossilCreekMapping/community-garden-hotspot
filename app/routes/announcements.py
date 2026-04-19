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

@announcements.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    post = db.session.get(Announcement, id)
    if not post:
        flash('Announcement not found', 'danger')
        return redirect(url_for('announcements.index'))
    if current_user.role != 'admin' and post.author_id != current_user.id:
        flash('Not authorized', 'danger')
        return redirect(url_for('announcements.index'))
    if request.method == 'POST':
        post.title = request.form.get('title')
        post.content = request.form.get('content')
        post.is_pinned = 'is_pinned' in request.form
        db.session.commit()
        flash('Announcement updated.', 'success')
        return redirect(url_for('announcements.index'))
    return render_template('announcements/edit.html', post=post)

@announcements.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    post = db.session.get(Announcement, id)
    if not post:
        flash('Announcement not found', 'danger')
        return redirect(url_for('announcements.index'))
    if current_user.role != 'admin' and post.author_id != current_user.id:
        flash('Not authorized', 'danger')
        return redirect(url_for('announcements.index'))
    db.session.delete(post)
    db.session.commit()
    flash('Announcement deleted.', 'success')
    return redirect(url_for('announcements.index'))
