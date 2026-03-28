# MediCore - Hospital Management System

A comprehensive, production-grade hospital management system built with Django REST Framework and React. MediCore streamlines hospital operations by integrating patient registration, appointment scheduling, electronic health records (EHR), doctor schedules, ward/bed management, laboratory orders, pharmacy dispensing, billing, and medical reporting into a single unified platform.

---

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [API Documentation](#api-documentation)
- [User Roles & Permissions](#user-roles--permissions)
- [Business Logic](#business-logic)
- [Environment Variables](#environment-variables)
- [Roadmap](#roadmap)
- [License](#license)

---

## Features

### Patient Management
- Patient registration with demographics, contact info, and next-of-kin details
- Medical history tracking with allergies, chronic conditions, and surgical history
- Insurance information management with policy verification
- Patient search and filtering by MRN, name, phone, or status

### Appointment Scheduling
- Doctor schedule management with configurable time slots
- Appointment booking, rescheduling, and cancellation
- Automated appointment reminders via Celery tasks
- Calendar view with daily, weekly, and monthly perspectives
- Conflict detection for double-booking prevention

### Electronic Health Records (EHR)
- Comprehensive medical records per encounter
- Diagnosis recording with ICD-10 code support
- Prescription management with drug interaction awareness
- Vital signs tracking with trend visualization
- Clinical notes with SOAP format support

### Ward & Bed Management
- Ward creation with bed capacity tracking
- Patient admission, discharge, and transfer (ADT) workflows
- Real-time bed occupancy dashboard
- Bed assignment with ward-type filtering (ICU, General, Pediatric, etc.)

### Laboratory
- Lab test catalog with categorized test types
- Lab order creation linked to patient encounters
- Result entry with reference ranges and abnormal flagging
- Order status tracking (Ordered, Collected, Processing, Completed)

### Pharmacy
- Medicine inventory management with stock tracking
- Prescription fulfillment and dispensing workflows
- Low-stock alerts with configurable thresholds
- Dispensing history per patient

### Billing
- Automated bill generation from services rendered
- Itemized billing with service categories
- Payment processing with multiple payment methods
- Insurance claim generation and tracking
- Outstanding balance reporting

### Reports & Analytics
- Patient demographics summary
- Appointment utilization reports
- Revenue and billing analytics
- Ward occupancy statistics
- Laboratory workload reports

---

## Architecture

```
                    +------------------+
                    |   Nginx Reverse  |
                    |      Proxy       |
                    +--------+---------+
                             |
              +--------------+--------------+
              |                             |
     +--------v--------+          +--------v--------+
     |  React Frontend |          |  Django Backend  |
     |  (Port 3000)    |          |  (Port 8000)     |
     +-----------------+          +--------+---------+
                                           |
                          +----------------+----------------+
                          |                |                |
                 +--------v-----+  +-------v------+  +-----v--------+
                 |  PostgreSQL  |  |    Redis      |  |   Celery     |
                 |  (Port 5432) |  |  (Port 6379)  |  |   Worker     |
                 +--------------+  +--------------+  +--------------+
```

- **Nginx** serves as a reverse proxy routing `/api` to Django and `/` to React
- **Django REST Framework** provides the RESTful API with token-based authentication
- **React** delivers the single-page application with Redux state management
- **PostgreSQL** stores all relational data
- **Redis** serves as Celery broker and Django cache backend
- **Celery** handles asynchronous tasks (appointment reminders, report generation)

---

## Tech Stack

| Layer        | Technology                          |
|--------------|-------------------------------------|
| Backend      | Python 3.11, Django 5.0, DRF 3.15   |
| Frontend     | React 18, Redux Toolkit, Axios      |
| Database     | PostgreSQL 16                       |
| Cache/Broker | Redis 7                             |
| Task Queue   | Celery 5.3                          |
| Web Server   | Nginx 1.25                          |
| Containers   | Docker, Docker Compose              |
| Auth         | JWT (SimpleJWT)                     |

---

## Project Structure

```
medicore/
├── README.md
├── docker-compose.yml
├── .env.example
├── .gitignore
├── backend/
│   ├── requirements.txt
│   ├── manage.py
│   ├── config/
│   │   ├── __init__.py
│   │   ├── settings/
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   ├── dev.py
│   │   │   └── prod.py
│   │   ├── urls.py
│   │   ├── wsgi.py
│   │   └── celery.py
│   ├── apps/
│   │   ├── accounts/       # User auth, profiles, roles
│   │   ├── patients/       # Patient registration, history
│   │   ├── appointments/   # Scheduling, time slots
│   │   ├── ehr/            # Medical records, prescriptions
│   │   ├── wards/          # Bed/ward management, ADT
│   │   ├── laboratory/     # Lab orders, results
│   │   ├── pharmacy/       # Medicines, dispensing
│   │   ├── billing/        # Bills, payments, claims
│   │   └── reports/        # Analytics, report generation
│   └── utils/
│       ├── __init__.py
│       ├── pagination.py
│       └── exceptions.py
├── frontend/
│   ├── package.json
│   ├── public/
│   │   └── index.html
│   └── src/
│       ├── index.js
│       ├── App.jsx
│       ├── api/
│       ├── components/
│       ├── pages/
│       ├── store/
│       ├── hooks/
│       └── styles/
└── nginx/
    └── nginx.conf
```

---

## Getting Started

### Prerequisites

- Docker and Docker Compose installed
- Git

### Quick Start with Docker

```bash
# Clone the repository
git clone https://github.com/your-org/medicore.git
cd medicore

# Copy environment variables
cp .env.example .env

# Build and start all services
docker-compose up --build

# Run database migrations
docker-compose exec backend python manage.py migrate

# Create superuser
docker-compose exec backend python manage.py createsuperuser

# Access the application
# Frontend: http://localhost
# Backend API: http://localhost/api/
# Admin Panel: http://localhost/api/admin/
```

### Local Development Setup

#### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Set environment
export DJANGO_SETTINGS_MODULE=config.settings.dev

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Start development server
python manage.py runserver
```

#### Frontend

```bash
cd frontend
npm install
npm start
```

---

## API Documentation

### Authentication

All API endpoints (except login and registration) require JWT authentication.

```
POST /api/auth/login/          - Obtain JWT token pair
POST /api/auth/refresh/        - Refresh access token
POST /api/auth/register/       - Register new user
```

### Core Endpoints

```
# Patients
GET    /api/patients/                    - List patients
POST   /api/patients/                    - Create patient
GET    /api/patients/{id}/               - Retrieve patient
PUT    /api/patients/{id}/               - Update patient
GET    /api/patients/{id}/medical-history/ - Patient medical history

# Appointments
GET    /api/appointments/                - List appointments
POST   /api/appointments/                - Book appointment
PATCH  /api/appointments/{id}/cancel/    - Cancel appointment
GET    /api/appointments/doctor-schedule/ - Doctor schedules
GET    /api/appointments/available-slots/ - Available time slots

# EHR
GET    /api/ehr/records/                 - List medical records
POST   /api/ehr/records/                 - Create medical record
POST   /api/ehr/diagnoses/              - Record diagnosis
POST   /api/ehr/prescriptions/          - Create prescription
POST   /api/ehr/vital-signs/            - Record vital signs

# Wards
GET    /api/wards/                       - List wards
GET    /api/wards/{id}/beds/            - Ward beds
POST   /api/wards/admissions/           - Admit patient
POST   /api/wards/discharges/           - Discharge patient
POST   /api/wards/transfers/            - Transfer patient

# Laboratory
GET    /api/lab/tests/                   - List available tests
POST   /api/lab/orders/                  - Create lab order
PATCH  /api/lab/orders/{id}/results/    - Enter lab results

# Pharmacy
GET    /api/pharmacy/medicines/          - List medicines
POST   /api/pharmacy/dispensing/         - Dispense medicine
GET    /api/pharmacy/stock-alerts/       - Low stock alerts

# Billing
GET    /api/billing/bills/               - List bills
POST   /api/billing/bills/               - Create bill
POST   /api/billing/payments/            - Record payment
POST   /api/billing/insurance-claims/    - Submit insurance claim

# Reports
GET    /api/reports/dashboard/           - Dashboard statistics
GET    /api/reports/patient-demographics/ - Demographics report
GET    /api/reports/revenue/             - Revenue report
GET    /api/reports/occupancy/           - Ward occupancy report
```

---

## User Roles & Permissions

| Role          | Description                                                  |
|---------------|--------------------------------------------------------------|
| Admin         | Full system access. Manages users, settings, and all modules |
| Doctor        | Access to patients, EHR, appointments, lab orders, prescriptions |
| Nurse         | Access to patients, vital signs, ward management, medication administration |
| Receptionist  | Patient registration, appointment scheduling, basic billing  |
| Lab Tech      | Laboratory test management, order processing, result entry   |
| Pharmacist    | Medicine inventory, prescription fulfillment, dispensing      |
| Patient       | View own appointments, medical records, and bills            |

### Permission Matrix

| Module        | Admin | Doctor | Nurse | Receptionist | Lab Tech | Pharmacist | Patient |
|---------------|-------|--------|-------|--------------|----------|------------|---------|
| User Mgmt     | CRUD  | -      | -     | -            | -        | -          | -       |
| Patients       | CRUD  | RU     | RU    | CRU          | R        | R          | R(own)  |
| Appointments   | CRUD  | RU     | R     | CRUD         | -        | -          | CR(own) |
| EHR            | CRUD  | CRUD   | CRU   | -            | R        | R          | R(own)  |
| Wards          | CRUD  | RU     | CRUD  | R            | -        | -          | -       |
| Lab Orders     | CRUD  | CR     | CR    | -            | CRUD     | -          | R(own)  |
| Pharmacy       | CRUD  | R      | R     | -            | -        | CRUD       | -       |
| Billing        | CRUD  | R      | -     | CRU          | -        | -          | R(own)  |
| Reports        | R     | R      | R     | R            | R        | R          | -       |

---

## Business Logic

### Appointment Flow
1. Receptionist checks doctor availability via schedule/time slots
2. Time slot is reserved and appointment is created with status "Scheduled"
3. Celery task sends reminder 24 hours before appointment
4. Doctor marks appointment as "In Progress" when patient arrives
5. After consultation, appointment is marked "Completed"
6. Cancellations free up the time slot for rebooking

### Patient Admission Flow
1. Doctor orders admission; receptionist initiates
2. System checks available beds in requested ward type
3. Bed is assigned and marked as "Occupied"
4. Patient status changes to "Admitted"
5. On discharge, bed is freed and discharge summary is created
6. Billing is finalized with all service charges

### Lab Order Flow
1. Doctor creates lab order from patient encounter
2. Lab technician receives order and collects sample
3. Order status moves through: Ordered -> Collected -> Processing -> Completed
4. Results are entered with reference ranges
5. Abnormal results are flagged for doctor review
6. Results are attached to the patient's medical record

### Prescription Flow
1. Doctor creates prescription during encounter
2. Prescription is sent to pharmacy queue
3. Pharmacist verifies and dispenses medication
4. Stock is automatically decremented
5. Low-stock alerts trigger when inventory falls below threshold

### Billing Flow
1. Services generate bill items automatically (consultation, lab, pharmacy, ward)
2. Bill is compiled with itemized charges
3. Insurance coverage is applied if patient has active policy
4. Payment is recorded against the bill
5. Insurance claims are generated for covered services

---

## Environment Variables

See `.env.example` for all required environment variables. Key configurations:

- `SECRET_KEY` - Django secret key
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `CELERY_BROKER_URL` - Celery broker URL
- `EMAIL_*` - SMTP settings for notifications
- `JWT_*` - JWT token configuration

---

## Roadmap

### v1.0 (Current)
- [x] Patient registration and management
- [x] Appointment scheduling with doctor availability
- [x] Electronic health records (EHR)
- [x] Ward and bed management
- [x] Laboratory order management
- [x] Pharmacy and dispensing
- [x] Billing and payments
- [x] Role-based access control
- [x] Dashboard and basic reports

### v1.1 (Planned)
- [ ] Telemedicine / video consultation integration
- [ ] Mobile-responsive PWA
- [ ] SMS/WhatsApp notifications
- [ ] Drug interaction checking via external API
- [ ] ICD-10 code autocomplete and validation
- [ ] Barcode/QR scanning for patient identification
- [ ] Advanced analytics with chart visualizations

### v1.2 (Future)
- [ ] HL7 FHIR interoperability
- [ ] Multi-hospital / multi-branch support
- [ ] AI-assisted diagnosis suggestions
- [ ] Automated insurance eligibility verification
- [ ] Patient portal with self-service features
- [ ] Audit trail and compliance reporting (HIPAA)
- [ ] Integration with medical devices (vitals monitors)
- [ ] Multi-language support (i18n)

---

## License

This project is licensed under the MIT License. See the LICENSE file for details.
