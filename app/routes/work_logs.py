from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import WorkLog
from app import db
from datetime import datetime

work_logs = Blueprint('work_logs', __name__, url_prefix='/work-logs')

@work_logs.route('/')
@login_required
def index():
    logs = WorkLog.query.order_by(WorkLog.date.desc()).all()
    return render_template('work_logs/index.html', logs=logs)

@work_logs.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if request.method == 'POST':
        date_str = request.form.get('date')
        hours = request.form.get('hours')
        description = request.form.get('description')
        
        try:
            date = datetime.strptime(date_str, '%Y-%m-%d').date()
            hours_float = float(hours)
        except ValueError:
            flash('Invalid date or hours.', 'danger')
            return redirect(url_for('work_logs.create'))

        new_log = WorkLog(
            user_id=current_user.id,
            date=date,
            hours=hours_float,
            description=description
        )
        db.session.add(new_log)
        db.session.commit()
        flash('Work log saved successfully!', 'success')
        return redirect(url_for('work_logs.index'))
        
    return render_template('work_logs/create.html')
