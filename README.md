# CivicFix: Community Issue Reporting Platform

CivicFix is a web-based community issue reporting platform designed to help people report local problems and help administrators track their progress.

Built with Python, Flask, SQLite, HTML, and CSS, CivicFix provides a centralized interface for submitting community issues, searching reports, filtering them by category and priority, and managing their resolution status through an admin dashboard.

## Features

- **Community Issue Reporting:** Submit issues with a title, category, location, priority, reporter name, and description.
- **Issue Tracking:** View submitted community reports in one place.
- **Search Functionality:** Search reports using relevant issue information.
- **Category and Priority Filters:** Narrow down reports by issue category and priority level.
- **Admin Login:** Access the administrative dashboard using configured credentials.
- **Dashboard Statistics:** View total reports, pending issues, high-priority issues, and resolved issues.
- **Status Management:** Update issue status between Pending and Resolved.
- **Recent Reports:** Review the latest five reports from the dashboard.
- **Responsive Interface:** Use the application on desktop and smaller screens.

## Technology Stack

- **Backend:** Python, Flask
- **Database:** SQLite
- **Frontend:** HTML5, CSS3
- **Templating:** Jinja2
- **Authentication Utilities:** Werkzeug password hashing and Flask sessions

## Project Structure

```text
CivicFix/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── templates/
│   ├── index.html
│   ├── report.html
│   ├── issues.html
│   ├── dashboard.html
│   └── admin_login.html
└── static/
    ├── css/
    │   └── style.css
    ├── js/
    └── uploads/
```

The `static/js/` and `static/uploads/` directories should be included if they contain project files. The SQLite database is initialized by the application when needed.

## Getting Started

### Prerequisites

- Python 3.10 or a compatible version
- pip
- A web browser

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/CivicFix.git
cd CivicFix
```

Replace `YOUR-USERNAME` with your GitHub username.

### 2. Create a Virtual Environment

**Windows PowerShell:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, you can run the virtual environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

In Windows PowerShell, configure the required settings for the current terminal session:

```powershell
$env:CIVICFIX_SECRET_KEY = "REPLACE_WITH_A_RANDOM_SECRET_KEY"
$env:CIVICFIX_ADMIN_USERNAME = "your_admin_username"
$env:CIVICFIX_ADMIN_PASSWORD = "YOUR_STRONG_ADMIN_PASSWORD"
```

Use a long, randomly generated secret key and a strong, unique admin password. Never publish real credentials in the repository.

### 5. Run the Application

```powershell
python app.py
```

Open the following address in your browser:

`http://127.0.0.1:5000/`

## Application Pages

| Page | Route | Purpose |
|---|---|---|
| Home | `/` | View the homepage and navigation |
| Report an Issue | `/report` | Submit a community issue |
| All Issues | `/issues` | Browse, search, and filter reports |
| Admin Login | `/admin/login` | Sign in as an administrator |
| Dashboard | `/dashboard` | View statistics and manage recent reports |

The dashboard requires an authenticated admin session.

## Issue Categories

The application supports Roads, Waste, Streetlights, Water, Drainage, and Other.

## Priority Levels

- **Low:** Routine community issue
- **Medium:** Issue requiring attention
- **High:** Issue requiring urgent attention

Reports can be marked as **Pending** or **Resolved** by an authenticated administrator.



CivicFix — Small actions, meaningful change.
