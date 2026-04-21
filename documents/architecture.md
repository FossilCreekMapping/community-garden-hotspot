# Garden Commons: High-Level Architecture Design

## 1. System Overview

**Garden Commons** is a self-hosted, offline-capable community garden management system designed to run on a local Raspberry Pi hotspot (`woodhaven.local`). It serves as a unified digital hub for garden coordinators, educators, and volunteers to collaborate, track garden health, manage physical inventory, and view spatial data without requiring an active internet connection.

The application is a monolithic **Python/Flask** web application leveraging Server-Side Rendering (SSR) via **Jinja2** templates, with a responsive vanilla HTML/CSS/JS frontend.

## 2. Technology Stack

*   **Backend Framework**: Python 3, Flask
*   **Database**: SQLite (embedded, zero-configuration local database)
*   **ORM**: SQLAlchemy (with Flask-SQLAlchemy)
*   **Authentication**: Flask-Login (Session-based, PBKDF2:SHA256 password hashing)
*   **Frontend Templating**: Jinja2
*   **Styling**: Vanilla CSS (CSS Variables, Flexbox/Grid layouts)
*   **Frontend Interactivity**: Vanilla JavaScript (ES6)
*   **Mapping Interface**: Leaflet.js, Leaflet-Geoman (Open-source interactive maps)

## 3. High-Level Architecture Diagram

```mermaid
graph TD
    Client[Client Device - Mobile/Tablet Browser] -->|HTTP / WiFi Hotspot| FlaskApp(Flask Application Server)
    
    subgraph "Raspberry Pi (woodhaven.local)"
        FlaskApp
        
        subgraph "Application Core (app/)"
            Routes[Routing / Controllers]
            API[REST APIs - Map/Export]
            Models[Database Models]
            Templates[Jinja2 HTML Templates]
            Static[Static Assets - CSS/JS/Photos]
        end
        
        FlaskApp --> Routes
        FlaskApp --> API
        Routes --> Models
        API --> Models
        Routes --> Templates
        Templates ..-> Static
        
        Models <--> SQLite[(SQLite: instance/garden.db)]
        Static <--> FS[Local File System: Photo Uploads]
    end
```

## 4. Core Modules & Subsystems

The application logic is partitioned into modular blueprints based on business function:

### A. Authentication & Identity (`auth.py`, `User` model)
*   Handles user registrations, login sessions, and Role-Based Access Control (RBAC). 
*   Distinguishes between `Admin` (coordinators) and `Volunteer` roles.

### B. Garden Tracking (`zones.py`, `plants.py`, `harvest.py`, `watering.py`)
*   **Zones & Plants**: Defines distinct management areas and the crop species growing within them.
*   **Watering Logistics**: Manages schedules (daily, weekly) and allows volunteers to "check-in" to confirm tasks are complete.
*   **Harvests**: Tracks crop yields (in lbs) and their destination (e.g., Food Bank, personal, compost).

### C. Community Operations (`tasks.py`, `work_logs.py`, `announcements.py`)
*   **Tasks & Work Logs**: Drives community engagement by allowing users to claim tasks and log their volunteer hours. Powers the gamified dashboard leaderboard.
*   **Announcements**: A "bulletin board" system for admins to post pinned messages.

### D. Asset & Facility Management (`inventory.py`, `pests.py`)
*   **Inventory**: Tracks tool condition, quantities, and locations.
*   **Pest Reports**: A ticketing system for logging pests/diseases, tracking treatment, and resolving issues.

### E. Social Engagement (`photos.py`, `seeds.py`)
*   **Photo Gallery**: User-uploaded media associated with specific zones.
*   **Seed Swap**: A marketplace abstraction allowing members to list and claim available surplus seeds.

### F. Spatial Mapping (`map_view.py`, `map_api.py`)
*   Replaces external proprietary GIS systems (ArcGIS).
*   **Backend**: `GeoJSON` strings are stored alongside standard relational schemas (`Zones`, `Plants`, `MapFeatures`). 
*   **Frontend**: Asynchronous JavaScript fetches `GeoJSON` via REST API and renders it on a Leaflet map. Includes a drawing toolbar to allow administrators to digitize physical boundaries, paths, and points of interest dynamically.

## 5. Data Architecture (Key Entity Relationships)

```mermaid
erDiagram
    USER ||--o{ WORK_LOG : logs
    USER ||--o{ TASK : assigned
    USER ||--o{ HARVEST_LOG : harvests
    
    ZONE ||--o{ PLANT : contains
    ZONE ||--o{ WATERING_SCHEDULE : requires
    
    PLANT ||--o{ HARVEST_LOG : yields
    
    WATERING_SCHEDULE ||--o{ WATERING_CHECKIN : tracked_by
    
    %% Spatial integration points
    ZONE {
        string geojson "Spatial extent"
    }
    PLANT {
        string geojson "Point location"
    }
    INVENTORY {
        string geojson "Tool location"
    }
    MAP_FEATURE {
        string geojson "Ad-hoc spatial data"
    }
```

## 6. Deployment & Environment Strategy

The application is purpose-built to act as a resilient local network service.

1.  **Host Environment**: Designed to run natively on a Raspberry Pi or small local server bridging a WiFi Hotspot.
2.  **Stateless Server, Stateful Disk**: The database (`garden.db`) and uploaded images (`app/static/uploads/`) reside in specific, excluded directories to prevent accidental over-writes during source code updates.
3.  **Synchronization**: Changes are developed locally (e.g., macOS dev environment) and pushed to `woodhaven.local` via `rsync`.
4.  **Entry Point**: Executed as a simple background process/daemon via WSGI for lightweight environments or `run.sh` for development. Port defaults to `5001` to avoid common local system collisions.
