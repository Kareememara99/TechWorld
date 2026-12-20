# TechWorld | E-Commerce Web Application

\<p align="center">   \<strong>A Full-Featured Electronics E-Commerce Platform\</strong>   \<br />   Built with Python, Flask, and Microsoft SQL Server. \</p>

\<p align="center">   \<img src="[https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white](https://img.shields.io/badge/Flask-3.x-000000?logo=flask\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/SQL%20Server-Microsoft-CC2927?logo=microsoftsqlserver&logoColor=white](https://img.shields.io/badge/SQL%20Server-Microsoft-CC2927?logo=microsoftsqlserver\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/Frontend-HTML%20%7C%20CSS%20%7C%20JavaScript-E34F26](https://img.shields.io/badge/Frontend-HTML%20%7C%20CSS%20%7C%20JavaScript-E34F26)" /> \</p>

---

## 👥 Project Team

| Name              | Student ID |
| ----------------- | ---------: |
| **Kareem Emara**  |    2304032 |
| **Mazen Ibrahim** |    2304122 |
| **Hamdy Mabrouk** |    2304121 |
| **Ahmed Khyal**   |    2304125 |

---

## 📌 Project Overview

**TechWorld** is a web-based electronics e-commerce platform developed to provide customers with a complete online shopping experience and administrators with tools to manage store operations.

The platform combines product browsing, product variants, inventory management, shopping cart, checkout, promotional codes, order management, shipping, tracking, reviews, and administration in one integrated application.

The backend is developed using **Python and Flask**, while **Microsoft SQL Server** is used as the relational database management system.

## ✨ Main Features

### 🛍️ Customer Storefront

- Browse electronics products and categories.
- Explore products by brand and category.
- View detailed product information, specifications, and images.
- Select product variants such as color, storage, RAM, and size.
- Filter products by brand, category, maximum price, and availability.
- Sort products by price and rating.
- View product stock availability:
  - **In Stock:** More than 3 units.
  - **Low in Stock:** 1–3 units.
  - **Out of Stock:** 0 units.
- Add products to wishlist and compare products.
- Submit product ratings and reviews.

### 🛒 Shopping Cart & Checkout

- Add and remove products from the shopping cart.
- Update product quantities.
- Support customer and guest shopping sessions.
- Complete checkout with customer and shipping information.
- Apply promotional discount codes.
- Calculate order totals and shipping fees.

### 📦 Orders & Shipping

- View customer orders and order details.
- Manage order information.
- Store payment information and payment status.
- Manage shipments and tracking information.
- View shipment tracking updates.
- Submit return requests and manage returned items.

### 🛠️ Admin Dashboard

- Dedicated administrator authentication.
- Dashboard for store management.
- Manage products and product variants.
- Monitor product stock and inventory movements.
- Manage orders and related information.
- Configure shipping fees by governorate and city.
- Manage catalog availability and product information.

### 🔐 Accounts & Notifications

- Customer registration and login.
- Role-based access control for customers and administrators.
- Secure password hashing.
- Email-based password reset verification.
- Restock notification support.
- Arabic/English language interface.
- Light and dark theme support.

---

## 🧰 Technology Stack

| Component                 | Technology              |
| ------------------------- | ----------------------- |
| Backend                   | Python                  |
| Web Framework             | Flask                   |
| Database                  | Microsoft SQL Server    |
| Database Connectivity     | pyodbc                  |
| Frontend                  | HTML5, CSS3, JavaScript |
| Template Engine           | Jinja                   |
| Environment Configuration | python-dotenv           |
| Version Control           | Git & GitHub            |

---

## 🗄️ Database Design

TechWorld uses a relational database named **TechWorldDB**, designed to manage the main operations of an e-commerce system.

The database contains entities for customers, products, variants, shopping carts, orders, payments, shipping, inventory, promotions, and reviews.

### Entity Relationship Diagram (ERD)

The following diagram illustrates the database tables and their relationships.

\<p align="center">
&#x20; \<img src="database/erd/ERD.jpeg" alt="TechWorld Database Entity Relationship Diagram" width="100%" />
\</p>

### Database Entities

| Domain          | Tables                                                   | Description                                   |
| --------------- | -------------------------------------------------------- | --------------------------------------------- |
| Users           | `User`, `CustomerAddress`                                | Customer accounts, roles, and addresses       |
| Product Catalog | `Category`, `Brand`, `Product`                           | Product organization and information          |
| Product Details | `ProductVariant`, `ProductImage`, `ProductSpecification` | Variants, images, and specifications          |
| Shopping        | `Cart`, `CartItem`, `UserProductCollection`              | Shopping cart, wishlist, and comparison       |
| Orders          | `Orders`, `OrderItem`                                    | Customer orders and purchased products        |
| Payments        | `Payment`                                                | Payment records and status                    |
| Promotions      | `PromoCode`, `PromoCodeUsage`                            | Discount codes and usage tracking             |
| Shipping        | `ShippingZone`, `Shipment`, `ShipmentTracking`           | Shipping fees, shipments, and tracking        |
| Inventory       | `InventoryTransaction`, `RestockNotification`            | Inventory movements and restock notifications |
| Returns         | `ReturnRequest`, `ReturnItem`                            | Product return requests and items             |
| Reviews         | `ProductReview`                                          | Customer ratings and product reviews          |

### SQL Database Scripts

The `database/` directory contains the SQL resources:

- **DDL:** Initial database and schema creation script.
- **DML:** Reserved for seed and reference data scripts.
- **Migrations:** Incremental database changes.
- **Setup:** Optional database configuration scripts.
- **ERD:** Entity Relationship Diagram.

Main schema file:

`database/ddl/TechWorldDB_schema.sql`

> **Note:** The initial DDL script should be used when creating a fresh database. Migration scripts are intended for specific database states and should be reviewed before execution. Always back up an existing database before applying migrations.

---

## 📁 Repository Structure

```text
TechWorld/
│
├── app.py
├── db.py
├── create_admin.py
│
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── product_details.html
│   ├── cart.html
│   ├── checkout.html
│   ├── admin_dashboard.html
│   └── ...
│
├── static/
│   ├── css/
│   └── js/
│
├── database/
│   ├── ddl/
│   ├── dml/
│   ├── migrations/
│   ├── setup/
│   └── erd/
│
├── scripts/
│   └── catalog/
│
├── data/
│
├── docs/
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

### Important Directories

| Directory          | Purpose                                  |
| ------------------ | ---------------------------------------- |
| `templates/`       | HTML pages rendered using Jinja          |
| `static/css/`      | Application stylesheets                  |
| `static/js/`       | Frontend JavaScript files                |
| `database/`        | SQL scripts and database documentation   |
| `scripts/catalog/` | Catalog import and maintenance utilities |
| `data/`            | Catalog CSV files and related data       |
| `docs/`            | Project documentation                    |

---

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Kareememara99/TechWorld.git
cd TechWorld
```

### 2. Create a Virtual Environment

For Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Prepare SQL Server

Make sure the following are installed:

- Microsoft SQL Server.
- SQL Server Management Studio (SSMS).
- Microsoft ODBC Driver 18 for SQL Server.

Open the following file in SSMS:

```text
database/ddl/TechWorldDB_schema.sql
```

Execute the script to create the `TechWorldDB` database and its initial schema.

Review the migration scripts before applying any additional database changes.

### 5. Configure Environment Variables

Create a local `.env` file from the example:

```powershell
Copy-Item .env.example .env
```

Configure your database connection and application settings.

Example:

```env
FLASK_SECRET_KEY=your_secure_secret_key
FLASK_DEBUG=0

DB_DRIVER=ODBC Driver 18 for SQL Server
DB_SERVER=localhost
DB_NAME=TechWorldDB
DB_TRUSTED_CONNECTION=yes
DB_TRUST_SERVER_CERTIFICATE=yes

DEFAULT_SHIPPING_FEE=70
```

If SQL Server authentication is used, configure `DB_USERNAME` and `DB_PASSWORD`.

For email-based features, configure the SMTP variables in `.env` as well.

**Security:** Never upload your real `.env` file or credentials to GitHub.

### 6. Create an Administrator Account

After configuring the database and environment variables, run:

```bash
python create_admin.py
```

Follow the instructions to create or manage the administrator account.

### 7. Run the Application

```bash
python app.py
```

Open the local URL displayed in the terminal.

---

## 🧪 Catalog Utility Scripts

The `scripts/catalog/` directory contains utilities for managing catalog data.

| Script                              | Purpose                                                 |
| ----------------------------------- | ------------------------------------------------------- |
| `import_amazon_catalog.py`          | Import catalog product data                             |
| `import_amazon_data.py`             | Import product and variant data                         |
| `sync_amazon_ratings.py`            | Synchronize product ratings and review counts           |
| `repair_catalog_families.py`        | Repair product families and variant groupings           |
| `repair_samsung_s26_catalog.py`     | Compatibility entry point for Samsung catalog repair    |
| `reset_amazon_catalog_and_stock.py` | Reset catalog and stock data for the supported workflow |

These scripts are maintenance tools and are **not required to start the Flask application**.

Review each script before execution and back up the database before performing bulk data operations.

---

## 🔒 Security Considerations

- Keep `.env` out of version control.
- Use a strong Flask secret key.
- Do not commit database credentials or SMTP passwords.
- Avoid committing real customer information.
- Back up the database before running migrations.
- Validate user input and protect database operations.

---

## 🚀 Future Improvements

Potential improvements include:

- Automated application testing.
- Improved database documentation and synchronized ERD exports.
- Enhanced reporting and analytics.
- Additional payment gateway integrations.
- Deployment to a production hosting environment.


\<p align="center">
&#x20; \<strong>TechWorld — Your Destination for Electronics.\</strong>
&#x20; \<br />
&#x20; Built with teamwork, learning, and technology.
\</p>
