# 🌱 Garden Commons

A Flask-based community garden management system designed for local deployment. Track plants, log harvests, coordinate volunteers, share seeds, and keep the whole community connected — all from a single self-hosted app.

## Features

| Feature | Description |
|---|---|
| 🗺️ **Garden Zones** | Organize the garden into named zones and track what's planted where |
| 🌿 **Plant Tracking** | Log plants with species, planting dates, expected harvest dates, and days to maturity |
| 🥕 **Harvest Log** | Record harvests by weight and destination (personal, food bank, shared, compost) |
| 💧 **Watering Schedule** | Set up per-zone watering schedules and check in with one click when done |
| 📋 **Task Management** | Create, assign, and prioritize tasks with pending → in progress → completed workflow |
| ⏱️ **Work Logs** | Volunteers log hours — tracked on profiles and the community leaderboard |
| 🏆 **Leaderboard & Badges** | Top volunteers ranked by hours; auto-awarded badges for milestones |
| 📢 **Announcements** | Community board with pinnable posts from admins |
| 🌰 **Seed Swap** | List surplus seeds for the community to claim |
| 📸 **Photo Gallery** | Upload garden photos with captions, tagged by zone |
| 🐛 **Pest & Disease Log** | Report pests with severity levels, track treatments, mark resolved |
| 🧰 **Inventory** | Track shared tools and supplies with condition and location |
| 🌤️ **Weather Widget** | 3-day local forecast on the dashboard with frost warnings |
| 📥 **Data Export** | Download harvest logs and work logs as CSV for reporting |
| 🌐 **Public Landing Page** | Visitors can learn about the garden at `/welcome` without logging in |

## User Roles

- **Admin** — The first user to register becomes admin. Admins can create zones, add plants, manage schedules, and post announcements.
- **Volunteer** — All subsequent registrations. Volunteers can log work, log harvests, upload photos, offer/claim seeds, report pests, and manage their own tasks.

---

## Getting Started

### Local Development (Mac)

1. Open your terminal and navigate to the project directory:

   ```bash
   cd /Users/fossilcreek/Documents/local_dev/community-garden-hotspot
   ```

2. Run the setup script to install dependencies (only needed the first time):

   ```bash
   ./setup.sh
   ```

3. Start the application:

   ```bash
   ./run.sh
   ```

4. Access the app in your browser at: `http://localhost:5001` or `http://127.0.0.1:5001`
5. Visit the public landing page at: `http://localhost:5001/welcome`

*(Note: The app runs on Port `5001` to avoid conflicting with the macOS AirPlay Receiver on Port `5000`.)*

### Remote Deployment (woodhaven.local)

1. **Deploy Code**
   Open a **local terminal** on your Mac (not inside the SSH session) and use `rsync` to sync:

   ```bash
   cd /Users/fossilcreek/Documents/local_dev/community-garden-hotspot
   rsync -av --exclude 'venv' --exclude '__pycache__' --exclude 'instance' ./ doug@woodhaven.local:~/community-garden-hotspot/
   ```

   > **Note:** `--exclude 'instance'` prevents overwriting the remote database. Remove this flag if you intentionally want to push a fresh database.

2. **Start the Server**

   ```bash
   ssh doug@woodhaven.local
   cd ~/community-garden-hotspot
   ./setup.sh  # Only if you added new dependencies to requirements.txt
   ./run.sh
   ```

3. **Access the Live App**
   👉 **<http://woodhaven.local:5001/>**

---

## Project Structure

```
community-garden-hotspot/
├── app/
│   ├── __init__.py          # App factory, blueprint registration
│   ├── models.py            # All database models
│   ├── routes/
│   │   ├── auth.py          # Login, register, logout
│   │   ├── main.py          # Dashboard, profile
│   │   ├── zones.py         # Garden zones CRUD
│   │   ├── plants.py        # Plant tracking CRUD + filtering
│   │   ├── tasks.py         # Task management CRUD + filtering
│   │   ├── work_logs.py     # Volunteer work hour logging
│   │   ├── announcements.py # Community board CRUD
│   │   ├── inventory.py     # Tool/supply tracking CRUD
│   │   ├── harvest.py       # Harvest logging + stats
│   │   ├── watering.py      # Watering schedules + check-ins
│   │   ├── photos.py        # Photo gallery uploads
│   │   ├── seeds.py         # Seed swap listings
│   │   ├── pests.py         # Pest/disease reporting
│   │   ├── public.py        # Public landing page
│   │   └── export.py        # CSV data export
│   ├── templates/           # Jinja2 HTML templates
│   └── static/
│       ├── css/style.css    # All styles
│       ├── js/main.js       # Navigation, weather widget, alerts
│       └── uploads/         # User-uploaded photos
├── instance/
│   └── garden.db            # SQLite database (auto-created)
├── requirements.txt
├── wsgi.py                  # Entry point
├── setup.sh                 # Virtual environment + dependency setup
└── run.sh                   # Start the dev server
```

## Configuration

| Variable | Default | Description |
|---|---|---|
| `SECRET_KEY` | `default-dev-key` | Flask secret key (set via `.env` or environment variable) |
| `DATABASE_URL` | `sqlite:///garden.db` | Database connection string |
| `UPLOAD_FOLDER` | `app/static/uploads/` | Photo upload directory |
| `MAX_CONTENT_LENGTH` | `8MB` | Maximum file upload size |

The weather widget defaults to central US coordinates. To set your garden's location, edit the `lat` and `lng` values in `app/static/js/main.js` inside the `fetchWeather()` function.

## Troubleshooting

- **"AttributeError: module 'app' has no attribute 'run'"** — Make sure `app/__init__.py` uses `from app import models` instead of `import app.models` to avoid a naming collision.
- **Port 5000 is in use** — The app is configured for port `5001` in `wsgi.py`. Macs use port 5000 internally for AirPlay.
- **Lost SSH connection** — SSH drops you to `~` on reconnect. Run `cd ~/community-garden-hotspot` before `./run.sh`.
- **"hashlib has no attribute scrypt"** — The app uses `pbkdf2:sha256` for password hashing. If you see this error, an older version of `auth.py` may be in use.
- **Database schema mismatch** — If you add new models, delete `instance/garden.db` and restart the app. The schema is auto-created on startup. Back up your data first!
- **Photo upload fails** — Ensure `app/static/uploads/` exists (created automatically on startup). Max file size is 8MB. Accepted formats: PNG, JPG, GIF, WebP.
