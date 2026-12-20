# TechWorld — E-commerce Web Application

TechWorld is a Flask-based e-commerce application backed by Microsoft SQL Server. It includes a customer storefront, product catalog and variants, cart and checkout workflows, order tracking, and an admin area.

## Main features

- Customer registration, login, and account pages
- Product catalog with brand, category, price, sorting, and stock filters
- Product details and variants
- Shopping cart and checkout
- Orders and order tracking
- Wishlist and product comparison
- Admin dashboard and product management
- Shipping configuration and shipment tracking
- Optional email-based password reset and restock notifications (SMTP configuration required)

## Technology stack

- Python 3
- Flask
- Microsoft SQL Server
- `pyodbc`
- HTML, CSS, and JavaScript
- Jinja templates

## Repository structure

```text
TechWorld/
├── app.py                     # Flask application and routes
├── db.py                      # SQL Server connection helper
├── create_admin.py            # Interactive admin account creation/reset
├── requirements.txt           # Python dependencies
├── .env.example               # Environment variable template (no secrets)
├── templates/                 # Jinja HTML templates
├── static/
│   ├── css/                   # Stylesheets
│   └── js/                    # Front-end JavaScript
├── data/                      # Catalog CSVs and import audit files
├── database/
│   ├── ddl/                   # Full schema export (to be added)
│   ├── dml/                   # Seed/reference data scripts (to be added)
│   ├── migrations/            # Incremental SQL Server migrations
│   ├── setup/                 # Optional database setup scripts
│   └── erd/                   # ERD export (to be added)
├── docs/                      # Project notes and database guide
└── *.py                       # Catalog import/repair utilities
```

## Requirements

- Python 3.10 or newer recommended
- Microsoft SQL Server (local or remote)
- Microsoft ODBC Driver 18 for SQL Server
- Git

## Setup

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd TechWorld
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env`:

```powershell
Copy-Item .env.example .env
```

Edit `.env` with your SQL Server connection settings and a strong `FLASK_SECRET_KEY`. Do not commit `.env`.

### 5. Prepare the database

Create/configure `TechWorldDB` in SQL Server. The repository includes an initial DDL script at `database/ddl/TechWorldDB_schema.sql` and a supplied ERD image at `database/erd/TechWorld_ERD.webp`. The ERD has some differences from the DDL, so treat the DDL as authoritative and see `docs/DATABASE_GUIDE.md` before applying SQL. Do not run all migrations blindly; some overlap.

### 6. Run the application

```powershell
python app.py
```

Open the local URL printed by Flask in your browser.

## Admin account

After configuring the database and `.env`, run:

```powershell
python create_admin.py
```

Follow the prompts. The script asks for the admin name, email, and password; it does not store the password in the repository.

## Catalog utilities

The root-level Python utilities import, synchronize, or repair catalog data. Review each script's docstring and use its dry-run mode first. Scripts that support `--apply` only write changes when that flag is supplied. Keep the `data/` folder in place because scripts resolve CSV paths relative to the project root.

## Security notes

- Never commit `.env`, database passwords, SMTP app passwords, or real customer data.
- Use `.env.example` as a template only.
- Review catalog CSVs and audit files before making the repository public, especially if they contain licensed or externally sourced product data.
- Back up the SQL Server database before running migrations or maintenance scripts.

## Documentation

See `docs/` for the project update notes and `docs/DATABASE_GUIDE.md` for SQL/ERD organization and setup guidance.
