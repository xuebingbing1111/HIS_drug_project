# HIS Drug Management System 💊🏥

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/) [![FastAPI](https://img.shields.io/badge/FastAPI-green)](https://fastapi.tiangolo.com/) [![Vue 3](https://img.shields.io/badge/Vue-3-brightgreen)](https://vuejs.org/) [![Element Plus](https://img.shields.io/badge/Element-Plus-blue)](https://element-plus.org/) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

> **Language / 语言**：[中文](README.md) · [English](README.en.md)

A drug management system for hospital pharmacy and warehouse scenarios, covering the full flow of drug dictionary, supplier qualifications, procurement inbound, batch inventory, requisition transfer, stocktaking and smart alerts. Frontend-backend separated architecture: FastAPI backend provides REST APIs, Vue 3 + Element Plus frontend builds the admin UI, and MySQL stores business data.

> **📚 Project Note**: This is a course practical project, developed iteratively in phases according to a Software Requirements Specification (SRS). Phase 1 completed base profiles and the user system, phase 2 the batch inventory core, phase 3 the procurement domain and inbound/outbound documents, and phase 4 requisition transfer, stocktaking and alerts. Design comments for each phase are retained in the code to help study how the business is implemented step by step.

## 🎬 Screenshots

The screenshots below come from a **local real run** (test data, no real patient information), generated automatically by [`frontend9.15/frontend/scripts/capture_screenshots.mjs`](frontend9.15/frontend/scripts/capture_screenshots.mjs). Page data comes from the real backend API (not mock). Grouped by business module:

### Login & Dashboard

| Login | Dashboard (alerts + quick entries) |
|:---:|:---:|
| <img src="docs/screenshots/01-login.png" alt="Login" width="420"> | <img src="docs/screenshots/02-dashboard.png" alt="Dashboard" width="420"> |

### Drugs & Base Profiles

| Drug Dictionary | Drug Categories |
|:---:|:---:|
| <img src="docs/screenshots/03-drug-list.png" alt="Drug dictionary" width="420"> | <img src="docs/screenshots/04-categories.png" alt="Categories" width="420"> |

| Warehouses | Suppliers |
|:---:|:---:|
| <img src="docs/screenshots/05-warehouses.png" alt="Warehouses" width="420"> | <img src="docs/screenshots/06-suppliers.png" alt="Suppliers" width="420"> |

### Procurement

| Purchase Plan | Purchase Orders | Inbound |
|:---:|:---:|:---:|
| <img src="docs/screenshots/07-purchase-plan.png" alt="Purchase plan" width="300"> | <img src="docs/screenshots/08-purchase-orders.png" alt="Purchase orders" width="300"> | <img src="docs/screenshots/09-inbound.png" alt="Inbound" width="300"> |

### Inventory

| Batch Inventory | Inventory Alerts | Requisition Transfer |
|:---:|:---:|:---:|
| <img src="docs/screenshots/10-batches.png" alt="Batch inventory" width="300"> | <img src="docs/screenshots/11-alerts.png" alt="Alerts" width="300"> | <img src="docs/screenshots/12-applies.png" alt="Requisition" width="300"> |

### System Admin

| User Management |
|:---:|
| <img src="docs/screenshots/13-users.png" alt="User management" width="680"> |

## ✨ Features

- **Drug Dictionary**: Full-field maintenance of generic name, brand name, dosage form, specification, approval number, medical insurance code, essential/centralized-procurement/high-alert/cold-chain flags, and special narcotic/psychotropic/toxic/radioactive management flags
- **Tree-structured Categories**: Self-referencing `parent_id` multi-level categories, drugs linked to categories many-to-many
- **Batch Inventory**: Uses "drug + warehouse + batch number + expiry date" as the minimum inventory unit, with a composite unique key keeping accounts and stock clear
- **FEFO Smart Outbound**: Near-expiry-first by default (First Expired First Out), switchable to FIFO; expired batches are automatically blocked from outbound and can only be written off
- **Six Alert Engines**: Stockout, lower-limit, upper-limit, near-expiry, expiring, expired alerts, graded red/orange/yellow/blue with handling suggestions
- **Procurement Flow**: Auto-computed purchase suggestions → purchase order state machine and approval → inspection inbound → purchase returns, supporting partial receipt and in-transit quantities
- **Requisition Transfer**: Pharmacy online requisition → warehouse approval and outbound → pharmacy confirmation of receipt; overdue in-transit orders are auto-voided with inventory rollback
- **Stocktaking**: Creating a stocktake order locks a book-value snapshot; the warehouse is locked from inbound/outbound during stocktaking, and surplus/shortage differences go through approval
- **Supplier Management**: Supplier profiles and validity management for business licenses, drug trading licenses, GSP certificates, etc.
- **Permissions & Security**: JWT token login, graphical captcha, RBAC with 6 roles, frontend menu-level route guards
- **Audit Log**: Login, create, update, delete, approval and other key operations are fully traced; logs are append-only
- **Dashboard**: Alert summary and business overview on one screen

## 🏗️ Project Structure

```
HIS_drug_project/
├── his_drug.sql                          # DB script (21 tables + initial accounts and business data)
├── .gitignore
├── README.md / README.en.md              # This documentation (Chinese / English)
├── docs/screenshots/                     # Runtime screenshots for README (13 images)
├── drug_backend9.15 new/                 # Backend project
│   └── drug_backend/
│       ├── main.py                       # FastAPI entry (route registration, CORS, global exception handling)
│       ├── deps.py                       # Dependency injection (login check, role permission control)
│       ├── security_biz.py               # JWT sign/parse, PBKDF2 password hashing, password complexity check
│       ├── check_user.py                 # DB table and row count check script
│       ├── utils.py                      # Unified response wrapper, business exception BizError
│       ├── requirements.txt              # Python dependencies
│       ├── test_main.http                # API test file
│       ├── ApiService/                   # API route layer
│       │   ├── auth.py                   # Auth (captcha/login/logout/change password)
│       │   ├── usersApi.py               # User management
│       │   ├── warehousesApi.py          # Warehouse profiles
│       │   ├── categories.py             # Drug categories
│       │   ├── drugsApi.py               # Drug dictionary
│       │   ├── suppliersApi.py           # Suppliers
│       │   ├── batches.py                # Batch inventory
│       │   ├── inventory_batchesApi.py   # Batch inventory query
│       │   ├── transactions.py           # Inventory transactions
│       │   ├── alerts.py                 # Inventory alerts
│       │   ├── planApi.py                # Purchase plan
│       │   ├── purchasePlanApi.py        # Purchase suggestions
│       │   ├── inboundApi.py             # Inspection inbound
│       │   ├── returns.py                # Purchase returns
│       │   ├── applies.py                # Requisition transfer
│       │   └── stocktakes.py             # Stocktaking
│       ├── businessLogicModel/           # Pydantic request/response models
│       │   ├── businessModel.py
│       │   └── PurchaseModel.py
│       ├── config/                       # Config modules
│       │   ├── database.py               # DB engine and session management
│       │   └── globalConfig.py           # Global config (secret, outbound strategy, approval threshold)
│       ├── models/                       # SQLAlchemy ORM models
│       │   └── models_drug.py            # Entity classes for all 21 tables
│       └── SysCore/                      # Core domain services
│           ├── inventory.py              # The single entry for inventory changes (in/out, FEFO, expiry sync)
│           ├── alerts.py                 # Six-alert computation engine
│           ├── purchase_plan.py          # Purchase suggestion formula calculation
│           └── captcha.py                # PIL graphical captcha
└── frontend9.15/                         # Frontend project
    └── frontend/
        ├── index.html
        ├── package.json                  # Node dependencies and scripts
        ├── vite.config.js                # Vite config (/api proxy to 8080)
        ├── package-lock.json
        └── src/
            ├── App.vue
            ├── main.js                   # App entry
            ├── layout/MainLayout.vue     # Sidebar + topbar main layout
            ├── router/index.js           # Route table and global guards
            ├── stores/auth.js            # Pinia login state and permissions
            ├── styles/theme.css          # Global theme styles
            ├── utils/request.js          # Axios wrapper (token injection, unified error handling)
            └── views/                    # Business pages
                ├── Login.vue             # Login
                ├── Dashboard.vue         # Dashboard
                ├── base/Warehouses.vue   # Warehouse profiles
                ├── drug/                 # Drug dictionary, categories, create/edit
                ├── purchase/             # Suppliers, plans/orders, inbound, returns
                ├── inventory/            # Batches, transactions, alerts, requisition
                └── system/Users.vue      # User management
```

## 🚀 Quick Start

### Requirements

- Python 3.10+ (code uses `X | None` type syntax)
- Node.js 18+
- MySQL 5.7 / 8.0

### 1. Initialize the database

Log in to MySQL, create the database and import the script at the repo root:

```sql
CREATE DATABASE his_drug DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE his_drug;
SOURCE D:/develop/HIS_drug_project/his_drug.sql;
```

You can also run `his_drug.sql` directly in Navicat, MySQL Workbench or similar tools.

### 2. Modify the DB connection config

The default connection is in two backend files; edit them for your local MySQL account:

- `drug_backend9.15 new/drug_backend/config/database.py`
- `drug_backend9.15 new/drug_backend/config/globalConfig.py`

```python
# Default connection string (user root, password 123456, DB his_drug)
mysql+mysqldb://root:123456@localhost:3306/his_drug
```

> On Windows, if `mysqlclient` (the `mysqldb` driver) fails to install, run `pip install pymysql` and change the connection string prefix to `mysql+pymysql://`, leaving the rest unchanged.

### 3. Start the backend

```powershell
cd "drug_backend9.15 new/drug_backend"

# Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Start the service (listens on 127.0.0.1:8080)
python main.py
```

Once started, visit http://127.0.0.1:8080/ — seeing "HIS 药品管理系统 API 运行中" means it is working. API docs are at the auto-generated `/docs`.

### 4. Start the frontend

```powershell
cd frontend9.15/frontend

# Install dependencies
npm install

# Start the dev server (listens on 5173)
npm run dev
```

### 5. Access the app

Open http://localhost:5173 in a browser and log in with an initial account.

### Initial accounts

The DB script includes accounts for 6 roles, all with the **initial password `123456`**. Change it via "Change Password" after login:

| Account | Role | Description |
| --- | --- | --- |
| admin | System admin | All modules and user management |
| wh_admin | Warehouse admin | Procurement, inbound, inventory, transfer |
| pha_out | Outpatient pharmacist | Requisition, pharmacy inventory query |
| pha_in | Inpatient pharmacist | Requisition, pharmacy inventory query |
| director | Pharmacy director | Approval of large orders and stocktake differences |
| doctor | Clinician | Drug dictionary and inventory query |

## 📖 Usage Guide

### Business workflow

1. **Log in**: Enter account, password and captcha; the backend issues a JWT, and the frontend loads menus by role
2. **Maintain base profiles**: First create warehouses and the category tree, then enter the drug dictionary and supplier qualifications
3. **Create a purchase plan**: The system computes suggested quantities from the last 90 days' consumption, safety stock and in-transit quantity; confirm to generate a purchase order
4. **Order approval and receipt**: Orders flow "draft → pending approval → approved → purchasing → partially received → completed"; amounts over a threshold require director approval
5. **Inspection inbound**: Record batch number, expiry and trace code on receipt; stock increases only after approval and in-transit is deducted
6. **Daily inventory management**: Use batch inventory and transactions to track accounts and stock, handle alerts, requisition transfers and purchase returns
7. **Periodic stocktaking**: Create an order to lock book values, enter actual counts, and surplus/shortage differences auto-adjust inventory after approval

### Core business rules

- **Outbound strategy**: FEFO near-expiry-first by default (ascending expiry); set to `FIFO` in `globalConfig.py` to switch to first-in-first-out
- **Expiry interception**: Query and outbound auto-sync expiry flags; expired drugs cannot go out, only write-off
- **Stocktake lock**: A warehouse with a "stocktaking/pending approval" order is locked from all inbound/outbound
- **Large-order approval**: Orders over 10,000 CNY (`AUDIT_APPROVE_THRESHOLD`) require the pharmacy director as approver
- **Requisition in-transit**: After warehouse outbound, if the pharmacy does not confirm within 3 days, the order auto-voids and stock rolls back
- **Token validity**: JWT expires in 2 hours by default; re-login required after expiry

## 🛠️ Technical Architecture

### Backend stack

- **FastAPI**: High-performance async web framework, auto-generates OpenAPI docs
- **SQLAlchemy 2.0**: ORM with `Mapped` type annotations and `DeclarativeBase`
- **mysqlclient / PyMySQL**: MySQL drivers, switchable
- **PyJWT / python-jose**: JWT signing and verification
- **PBKDF2-HMAC-SHA256**: 100k-iteration salted slow password hashing with complexity checks
- **Pillow**: Generates graphical captcha with interference lines
- **uvicorn**: ASGI server, backend on port 8080

### Frontend stack

- **Vue 3**: Composition API + single-file components
- **Vite 5**: Fast build tool, dev proxy for `/api` to solve CORS
- **Element Plus**: Vue 3 enterprise component library
- **Pinia**: State management for token, user info and menu permissions
- **Vue Router**: Route table + global guards for login interception and menu-level permission checks
- **Axios**: Request interceptor injects Bearer Token; response interceptor handles the `{code, data, message}` envelope

### Architecture highlights

- **Frontend-backend separation**: Frontend 5173, backend 8080, communicating via REST APIs with Vite proxy
- **Single inventory entry**: All inventory changes go through `SysCore/inventory.py` — update batch table first, then append a transaction; the caller controls the transaction boundary
- **Documents separated from inventory**: Purchase orders and inbound/outbound documents are vouchers; only approval drives inventory changes, and the sole source of current stock is `drug_batch`
- **Tamper-proof transactions**: Inventory transactions only offer insert, no update/delete, satisfying audit retention requirements
- **Unified response and exceptions**: `BizError` business exception + global exception handler, with a unified response format agreed between frontend and backend
- **Soft delete**: Business documents are marked deleted via `is_deleted`; audit logs are permanently retained

## ⚠️ Notes

### Security notes

- This version is **course-demo level** and has not been hardened for production; do not use it for real hospital operations
- The DB connection string and JWT `SECRET_KEY` are hardcoded in config files; in production use environment variables and change the secret
- The captcha is kept in process memory; multi-instance deployment needs a shared store such as Redis
- The initial password `123456` is only for quick start; change it to a strong password with letters, digits and symbols before real use
- Do not commit `.env` or secret files (already ignored in `.gitignore`)

### Usage tips

- On first run, confirm MySQL is running and the connection string matches the imported DB name before starting the backend
- The frontend has many dependencies; if `npm install` fails, switch to a domestic npm mirror and retry
- Business data is all test-generated; alert and purchase suggestion results depend on these data, which is normal
- For API debugging use the root `test_main.http` or the FastAPI `/docs` page

## 🔍 Troubleshooting

1. **Backend DB connection error**: Check MySQL is running, the account/password/DB name in `database.py` are correct, and `his_drug.sql` is imported
2. **`pip install` mysqlclient fails**: Windows lacks a build environment; use `pip install pymysql` and change the prefix to `mysql+pymysql`
3. **Frontend API 404 / CORS**: Confirm the backend runs on 8080 and the frontend accesses it via the Vite proxy; do not request port 8080 directly
4. **No permission after login, redirected home**: The account's role lacks the current menu permission; switch to an appropriate role or adjust in user management
5. **Inbound/outbound blocked by warehouse lock**: The warehouse has an unfinished stocktake order; complete or cancel it first
6. **401 login expired**: JWT is valid for 2 hours; re-login

## 📝 Roadmap

- [x] Users, warehouses, drugs, suppliers base profiles and audit log
- [x] Batch inventory with FEFO/FIFO in/out and auto expiry interception
- [x] Purchase orders, inspection inbound, purchase returns full flow
- [x] Requisition transfer and stocktaking backend capabilities
- [x] Six-alert engine and dashboard
- [ ] Stocktaking frontend page (backend done, frontend route pending)
- [ ] Move config to environment variables (`.env`), remove hardcoded secrets
- [ ] Captcha and login state storage to Redis
- [ ] Docker Compose one-click deployment (MySQL + backend + frontend)
- [ ] Core business unit tests and API automated tests
- [ ] Alert notifications and report export

## 🤝 Contributing

Issues and Pull Requests are welcome!

## 📄 License

MIT License
