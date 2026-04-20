from datetime import datetime, timezone
from flask_login import UserMixin
from app import db

task_assignments = db.Table('task_assignments',
    db.Column('task_id', db.Integer, db.ForeignKey('tasks.id'), primary_key=True),
    db.Column('user_id', db.Integer, db.ForeignKey('users.id'), primary_key=True)
)

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, index=True, nullable=False)
    email = db.Column(db.String(120), unique=True, index=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='volunteer', nullable=False)
    bio = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    work_logs = db.relationship('WorkLog', backref='volunteer', lazy='dynamic')
    announcements = db.relationship('Announcement', backref='author', lazy='dynamic')
    tasks_created = db.relationship('Task', backref='creator', lazy='dynamic')
    tasks_assigned = db.relationship('Task', secondary=task_assignments, backref=db.backref('assignees', lazy='dynamic'))
    harvest_logs = db.relationship('HarvestLog', backref='harvester', lazy='dynamic')
    photos = db.relationship('GardenPhoto', backref='uploader', lazy='dynamic')
    seed_listings = db.relationship('SeedListing', backref='offered_by_user', lazy='dynamic', foreign_keys='SeedListing.offered_by')
    pest_reports = db.relationship('PestReport', backref='reporter', lazy='dynamic')
    badges = db.relationship('UserBadge', backref='user', lazy='dynamic')

class Zone(db.Model):
    __tablename__ = 'zones'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    geojson = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    plants = db.relationship('Plant', backref='zone', lazy='dynamic')
    photos = db.relationship('GardenPhoto', backref='zone', lazy='dynamic')
    watering_schedules = db.relationship('WateringSchedule', backref='zone', lazy='dynamic')
    pest_reports = db.relationship('PestReport', backref='zone', lazy='dynamic')

class Plant(db.Model):
    __tablename__ = 'plants'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    species = db.Column(db.String(100))
    status = db.Column(db.String(50), default='growing')  # growing, harvested, failed, dormant, transplanted
    zone_id = db.Column(db.Integer, db.ForeignKey('zones.id'))
    geojson = db.Column(db.Text)
    date_planted = db.Column(db.Date)
    expected_harvest_date = db.Column(db.Date)
    days_to_maturity = db.Column(db.Integer)
    notes = db.Column(db.Text)

    harvest_logs = db.relationship('HarvestLog', backref='plant', lazy='dynamic')

class Task(db.Model):
    __tablename__ = 'tasks'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    priority = db.Column(db.String(20), default='medium')  # urgent, high, medium, low
    status = db.Column(db.String(50), default='pending')  # pending, in_progress, completed
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    due_date = db.Column(db.Date)

class WorkLog(db.Model):
    __tablename__ = 'work_logs'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    hours = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text, nullable=False)

class Announcement(db.Model):
    __tablename__ = 'announcements'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    is_pinned = db.Column(db.Boolean, default=False)
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

class InventoryItem(db.Model):
    __tablename__ = 'inventory'
    id = db.Column(db.Integer, primary_key=True)
    item_name = db.Column(db.String(150), nullable=False)
    quantity = db.Column(db.Integer, default=0, nullable=False)
    condition = db.Column(db.String(50))
    location = db.Column(db.String(150))
    geojson = db.Column(db.Text)
    notes = db.Column(db.Text)

# ---- NEW MODELS ----

class HarvestLog(db.Model):
    __tablename__ = 'harvest_logs'
    id = db.Column(db.Integer, primary_key=True)
    plant_id = db.Column(db.Integer, db.ForeignKey('plants.id'), nullable=False)
    harvested_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    quantity_lbs = db.Column(db.Float, nullable=False)
    notes = db.Column(db.Text)
    destination = db.Column(db.String(100))  # personal, food_bank, shared, compost

class WateringSchedule(db.Model):
    __tablename__ = 'watering_schedules'
    id = db.Column(db.Integer, primary_key=True)
    zone_id = db.Column(db.Integer, db.ForeignKey('zones.id'), nullable=False)
    frequency = db.Column(db.String(50), nullable=False)  # daily, every_other_day, weekly, as_needed
    assigned_day = db.Column(db.String(20))  # monday, tuesday, etc. or null for daily
    notes = db.Column(db.Text)

    check_ins = db.relationship('WateringCheckIn', backref='schedule', lazy='dynamic')

class WateringCheckIn(db.Model):
    __tablename__ = 'watering_check_ins'
    id = db.Column(db.Integer, primary_key=True)
    schedule_id = db.Column(db.Integer, db.ForeignKey('watering_schedules.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship('User', backref='watering_check_ins')

class GardenPhoto(db.Model):
    __tablename__ = 'garden_photos'
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    caption = db.Column(db.String(300))
    zone_id = db.Column(db.Integer, db.ForeignKey('zones.id'))
    uploaded_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

class SeedListing(db.Model):
    __tablename__ = 'seed_listings'
    id = db.Column(db.Integer, primary_key=True)
    variety = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    quantity_available = db.Column(db.String(100))  # e.g. "~50 seeds", "1 packet"
    offered_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    status = db.Column(db.String(20), default='available')  # available, claimed, expired
    claimed_by_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    claimed_by_user = db.relationship('User', foreign_keys=[claimed_by_id], backref='seeds_claimed')

class PestReport(db.Model):
    __tablename__ = 'pest_reports'
    id = db.Column(db.Integer, primary_key=True)
    zone_id = db.Column(db.Integer, db.ForeignKey('zones.id'), nullable=False)
    reported_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    pest_name = db.Column(db.String(150), nullable=False)
    severity = db.Column(db.String(20), default='medium')  # low, medium, high
    description = db.Column(db.Text)
    treatment = db.Column(db.Text)
    is_resolved = db.Column(db.Boolean, default=False)
    date_reported = db.Column(db.Date, nullable=False)
    date_resolved = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

class UserBadge(db.Model):
    __tablename__ = 'user_badges'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    badge_name = db.Column(db.String(100), nullable=False)
    badge_icon = db.Column(db.String(10), nullable=False)  # emoji
    description = db.Column(db.String(200))
    earned_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

class MapFeature(db.Model):
    __tablename__ = 'map_features'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150))
    layer_type = db.Column(db.String(50)) # Boundary, Trail, Building, Planned Area, Water Body, Marker
    geometry_type = db.Column(db.String(50)) # Point, LineString, Polygon
    geojson = db.Column(db.Text)
    properties = db.Column(db.Text) # JSON string
    status = db.Column(db.String(50)) # e.g. for Planned Area
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
