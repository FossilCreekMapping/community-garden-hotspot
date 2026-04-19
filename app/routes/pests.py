from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import PestReport, Zone
from app import db
from datetime import datetime, date as date_type

pests = Blueprint('pests', __name__, url_prefix='/pests')

@pests.route('/')
@login_required
def index():
    show_resolved = request.args.get('resolved', '') == '1'
    if show_resolved:
        reports = PestReport.query.order_by(PestReport.date_reported.desc()).all()
    else:
        reports = PestReport.query.filter_by(is_resolved=False).order_by(PestReport.date_reported.desc()).all()
    return render_template('pests/index.html', reports=reports, show_resolved=show_resolved)

@pests.route('/report', methods=['GET', 'POST'])
@login_required
def create():
    zones = Zone.query.all()
    if request.method == 'POST':
        zone_id = request.form.get('zone_id', type=int)
        pest_name = request.form.get('pest_name')
        severity = request.form.get('severity')
        description = request.form.get('description')
        treatment = request.form.get('treatment')
        date_str = request.form.get('date_reported')

        try:
            report_date = datetime.strptime(date_str, '%Y-%m-%d').date() if date_str else date_type.today()
        except ValueError:
            report_date = date_type.today()

        report = PestReport(
            zone_id=zone_id,
            reported_by=current_user.id,
            pest_name=pest_name,
            severity=severity,
            description=description,
            treatment=treatment,
            date_reported=report_date
        )
        db.session.add(report)
        db.session.commit()
        flash('Pest report filed. The community has been alerted!', 'success')
        return redirect(url_for('pests.index'))

    return render_template('pests/create.html', zones=zones)

@pests.route('/<int:id>/resolve', methods=['POST'])
@login_required
def resolve(id):
    report = db.session.get(PestReport, id)
    if not report:
        flash('Report not found', 'danger')
        return redirect(url_for('pests.index'))
    report.is_resolved = True
    report.date_resolved = date_type.today()
    treatment = request.form.get('treatment')
    if treatment:
        report.treatment = treatment
    db.session.commit()
    flash('Pest issue marked as resolved!', 'success')
    return redirect(url_for('pests.index'))

@pests.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    report = db.session.get(PestReport, id)
    if not report:
        flash('Report not found', 'danger')
        return redirect(url_for('pests.index'))
    if report.reported_by != current_user.id and current_user.role != 'admin':
        flash('Not authorized', 'danger')
        return redirect(url_for('pests.index'))
    db.session.delete(report)
    db.session.commit()
    flash('Report deleted.', 'success')
    return redirect(url_for('pests.index'))
