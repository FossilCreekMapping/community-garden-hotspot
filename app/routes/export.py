import csv
import io
from flask import Blueprint, Response
from flask_login import login_required
from app.models import HarvestLog, WorkLog
from app import db

export = Blueprint('export', __name__, url_prefix='/export')

@export.route('/harvest-csv')
@login_required
def harvest_csv():
    logs = HarvestLog.query.order_by(HarvestLog.date.desc()).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Date', 'Plant', 'Harvested By', 'Quantity (lbs)', 'Destination', 'Notes'])
    for log in logs:
        writer.writerow([
            log.date,
            log.plant.name if log.plant else '',
            log.harvester.username if log.harvester else '',
            log.quantity_lbs,
            log.destination or '',
            log.notes or ''
        ])
    response = Response(output.getvalue(), mimetype='text/csv')
    response.headers['Content-Disposition'] = 'attachment; filename=harvest_report.csv'
    return response

@export.route('/worklogs-csv')
@login_required
def worklogs_csv():
    logs = WorkLog.query.order_by(WorkLog.date.desc()).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Date', 'Volunteer', 'Hours', 'Description'])
    for log in logs:
        writer.writerow([
            log.date,
            log.volunteer.username if log.volunteer else '',
            log.hours,
            log.description
        ])
    response = Response(output.getvalue(), mimetype='text/csv')
    response.headers['Content-Disposition'] = 'attachment; filename=work_logs_report.csv'
    return response
