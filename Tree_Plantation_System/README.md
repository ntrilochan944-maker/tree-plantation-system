# Tree Plantation and Monitoring System 🌲

A complete, professional, production-grade web application engineered to manage, monitor, and analyze urban afforestation initiatives, tree health lifecycles, and community plantation drives.

Built with **Python Flask**, **MySQL**, **Chart.js**, **Font Awesome**, and modern **HTML5/CSS3/JavaScript**.

---

## 📸 Key Features

- **Environmental-Themed Dashboard**:
  - Forest green UI palette (`#166534`), rounded cards, subtle shadows, and responsive layout.
  - 6 Real-time KPI statistics cards: Total Trees Planted, Healthy Trees, Trees Needing Attention, Total Locations, Survival Rate, and Total Maintenance Activities.
  - 4 Dynamic interactive Chart.js visualizations:
    - Monthly Plantation Statistics (Bar chart)
    - Tree Health Distribution (Doughnut chart)
    - Tree Growth Progress (Initial vs Current Height by Species)
    - Location-wise Plantation Statistics (Horizontal bar chart)
  - Recent plantation activity and newly registered trees feeds.

- **Tree Registration Module**:
  - Auto-generation of standardized Tree IDs (e.g. `TREE-2026-0001`).
  - Tracks botanical species, plantation dates, location, GPS latitude/longitude, initial height, current height, health status, watering frequency, and care notes.
  - Multi-parameter live searching (code, name, species) and filtering (species, health status, location).
  - Modal view for viewing complete tree profile with historical inspection and maintenance timelines.
  - Complete edit and delete capabilities.

- **Plantation Event Management**:
  - Organizes civic and corporate plantation drives with event name, date, site, trees planted, and organizer details.
  - Add, edit, delete, and search functionality.

- **Tree Monitoring & Health Audits**:
  - Logs regular field inspections: height progression, health status (`Healthy`, `Needs Attention`, `Critical`, `Dead`), watering condition, and pathogen observations.
  - Automatically updates the tree's current height and health status upon submission of an inspection.

- **Maintenance & Field Care Module**:
  - Tracks care operations: Deep Watering, Organic Fertilization, Pruning, and Disease/Pest Treatments.
  - Records field personnel, materials used, and observations.

- **Geographic Location Management**:
  - Tracks afforestation sites, land area in square meters, and GPS coordinates.
  - Real-time location breakdown showing total trees and health distribution per site.
  - Direct links to map coordinates.

- **Reports & Ecological Analytics**:
  - Biodiversity species distribution tables and survival indices.
  - Printable reports (with dedicated CSS `@media print` rules).
  - One-click CSV dataset downloads for Trees, Monitoring Logs, and Maintenance Activities.

- **Role-Based Authentication**:
  - Administrative session management with signed session cookies and Werkzeug password hashing.
  - Route protection decorator (`@login_required`) across all managerial endpoints.

---

## 🗂️ Project Directory Structure

```text
Tree_Plantation_System/
├── backend/
│   ├── app.py                # Flask application factory, routes registration & error handlers
│   ├── database.py           # MySQL connection pool, parameterized queries & multi-driver fallback
│   ├── routes.py             # Core routes, API endpoints, and CSV export handlers
│   └── auth.py               # Admin login, logout, session management & auth decorator
├── database/
│   └── tree_plantation.sql   # Complete SQL schema, constraints, indexes & realistic seed data
├── frontend/
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css     # Modern forest green styling, responsive grid & modal components
│   │   ├── js/
│   │   │   ├── script.js     # Modal controllers, validation, and AJAX details loader
│   │   │   └── charts.js     # Chart.js initialization consuming JSON metrics API
│   │   └── images/
│   │       └── logo.svg      # Custom SVG vector brand logo
│   └── templates/
│       ├── base.html         # Master layout with responsive drawer & topbar
│       ├── login.html        # Clean admin authentication page
│       ├── dashboard.html    # KPI cards, Chart.js canvases & recent logs
│       ├── trees.html        # Tree catalog with search & multi-filter
│       ├── add_tree.html     # Tree registration & edit form
│       ├── plantation.html   # Plantation drives management
│       ├── monitoring.html   # Inspection & health audit log
│       ├── maintenance.html  # Care tasks log (watering, pruning, etc.)
│       ├── locations.html    # Plantation site density & health cards
│       └── reports.html      # Analytics tables, print view & CSV exports
├── setup_db.py               # Automated MySQL connection test & schema importer
├── test_app.py               # Unit testing suite covering all views & APIs
├── requirements.txt          # Python package dependencies
├── .env.example              # Environment variables template
├── .gitignore                # Git ignore configuration
└── README.md                 # Documentation and setup guide
```

---

## 🚀 Windows Installation & Setup Guide

### 1. Prerequisites
- **Python 3.10+**: Ensure Python is installed and added to your `PATH`.
- **MySQL / MariaDB Server**: Available via:
  - **XAMPP** (recommended for beginners: click *Start* next to MySQL in XAMPP Control Panel)
  - **WampServer** or **Laragon**
  - **MySQL Community Server / Workbench** (Windows Service)

---

### 2. Setup MySQL Database

1. Open your MySQL client (XAMPP phpMyAdmin, MySQL Workbench, or Command Line).
2. Start the MySQL service on port `3306` (or `3307`).
3. You can import the database in **one step** using the provided `setup_db.py` script, or manually:

#### Option A: Automatic Setup (Recommended)
```powershell
python setup_db.py
```
This tests connectivity, creates the database `tree_plantation_db`, builds all 6 tables, and populates realistic seed data.

#### Option B: Manual SQL Import
Using MySQL CLI:
```powershell
mysql -u root -p < database/tree_plantation.sql
```
Or in **phpMyAdmin**:
1. Click **Import** tab.
2. Choose file: `database/tree_plantation.sql`.
3. Click **Go**.

---

### 3. Configure Environment Variables
Copy `.env.example` to `.env`:
```powershell
copy .env.example .env
```

Edit `.env` if your MySQL configuration differs from defaults:
```ini
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_NAME=tree_plantation_db

SECRET_KEY=forest-green-tree-plantation-secret-key-2026
FLASK_DEBUG=True
PORT=5000
```

---

### 4. Install Python Dependencies
Create and activate a virtual environment:
```powershell
# Create venv
python -m venv venv

# Activate venv on Windows (PowerShell)
.\venv\Scripts\Activate.ps1

# Install requirements
pip install -r requirements.txt
```

---

### 5. Run the Application
Start the Flask development server:
```powershell
python backend/app.py
```

Open your browser and navigate to:
👉 **[http://127.0.0.1:5000](http://127.0.0.1:5000)**

---

## 🔐 Default Admin Credentials

| Parameter | Value |
| :--- | :--- |
| **Username** | `admin` |
| **Password** | `admin123` |
| **Role** | Super Administrator |

*(Credentials can be modified in the `admins` table with hashed passwords).*

---

## 🧪 Running Automated Tests

Run the complete test suite to verify routes, templates, authentication, and CSV exports:
```powershell
python test_app.py
```

Expected output:
```text
Ran 14 tests in 2.2s
OK
```

---

## 📤 GitHub Upload Instructions

To publish this project to GitHub:

1. **Initialize Git repository**:
   ```powershell
   git init
   ```

2. **Add files**:
   ```powershell
   git add .
   ```

3. **Commit initial release**:
   ```powershell
   git commit -m "Initial commit: Complete Tree Plantation and Monitoring System"
   ```

4. **Link to GitHub repository**:
   Create a new empty repository on [GitHub](https://github.com/new) named `Tree_Plantation_System`.
   ```powershell
   git branch -M main
   git remote add origin https://github.com/<YOUR_GITHUB_USERNAME>/Tree_Plantation_System.git
   ```

5. **Push source code**:
   ```powershell
   git push -u origin main
   ```

---

## 🛡️ License
Open-source under the [MIT License](LICENSE). Built for urban environmental conservation initiatives.
