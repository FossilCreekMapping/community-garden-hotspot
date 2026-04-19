from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import Task, User
from app import db
from datetime import datetime

tasks = Blueprint('tasks', __name__, url_prefix='/tasks')

@tasks.route('/')
@login_required
def index():
    priority_map = {'urgent': 1, 'high': 2, 'medium': 3, 'low': 4}
    all_tasks = Task.query.all()
    
    # Priority sorting
    sorted_tasks = sorted(all_tasks, key=lambda t: priority_map.get(t.priority.lower(), 5))
    
    return render_template('tasks/index.html', tasks=sorted_tasks)

@tasks.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    users = User.query.all()
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        priority = request.form.get('priority')
        due_date_str = request.form.get('due_date')
        assignee_ids = request.form.getlist('assignees')

        due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date() if due_date_str else None
        
        new_task = Task(
            title=title, description=description, 
            priority=priority, due_date=due_date,
            created_by=current_user.id
        )

        for uid in assignee_ids:
            user = db.session.get(User, int(uid))
            if user:
                new_task.assignees.append(user)
                
        db.session.add(new_task)
        db.session.commit()
        flash('Task assigned successfully.', 'success')
        return redirect(url_for('tasks.index'))

    return render_template('tasks/create.html', users=users)

@tasks.route('/<int:id>/complete', methods=['POST'])
@login_required
def complete(id):
    task = db.session.get(Task, id)
    if task:
        task.status = 'completed'
        db.session.commit()
        flash('Task marked as completed!', 'success')
    return redirect(url_for('tasks.index'))
