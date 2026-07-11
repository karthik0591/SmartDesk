# SmartDesk 🚀

SmartDesk is an AI-augmented IT service desk and asset management platform. It streamlines IT support by leveraging Machine Learning to automatically triage incoming tickets (predicting category and priority) and surfacing similar historical resolutions to assist support agents.

## ✨ Features

- **Role-Based Access Control (RBAC):** Three distinct roles (`employee`, `agent`, `admin`) with appropriate permissions across the stack.
- **Smart Triage:** Incoming tickets are automatically classified using Scikit-Learn (Logistic Regression trained on historical data) via an asynchronous Celery task.
- **AI Suggested Resolutions:** Suggests historical resolution notes to agents for incoming tickets based on TF-IDF semantic similarity.
- **SLA Breach Monitoring:** A Celery Beat task that automatically runs every 5 minutes to monitor and log SLA (Service Level Agreement) breaches.
- **Asset Management:** Link hardware assets to support tickets.
- **Admin Dashboard:** Visualized metrics (Category & Status distribution) powered by Chart.js.
- **Modern UI:** Built with Angular 19 utilizing standalone components and a stunning Glassmorphism aesthetic.

---

## 🛠️ Tech Stack

**Backend**
- Python 3 / Django 5 / Django REST Framework
- SQLite (Configured to be easily swappable with PostgreSQL)
- Celery + Django-Celery-Beat (Asynchronous jobs and scheduled tasks)
- Scikit-Learn (Machine Learning Models)
- DRF-Spectacular (OpenAPI / Swagger documentation)

**Frontend**
- Angular (Latest) / TypeScript
- Chart.js & ng2-charts (Data Visualization)
- Vanilla CSS (Glassmorphism design system)

---

## 🚀 Setup Instructions

### 1. Backend Setup

Open a terminal and navigate to the backend directory:
```bash
cd backend
```

Create a virtual environment and install dependencies:
```bash
python -m venv venv
venv\Scripts\activate  # On Windows
pip install -r requirements.txt
```

Run database migrations:
```bash
python manage.py migrate
```

Seed the database with default Admin, SLAs, Assets, and synthetic ML data:
```bash
python manage.py seed_admin
python manage.py train_ml_model --generate 500
```

Start the Django development server:
```bash
python manage.py runserver
```

Start the Celery worker (in a separate terminal):
```bash
cd backend
venv\Scripts\activate
python -m celery -A smartdesk worker --pool=solo -l info
```

Start the Celery beat scheduler (in a separate terminal):
```bash
cd backend
venv\Scripts\activate
python -m celery -A smartdesk beat -l info
```

### 2. Frontend Setup

Open a terminal and navigate to the frontend directory:
```bash
cd frontend
```

Install dependencies and start the Angular development server:
```bash
npm install
npm start
```

### 3. Usage

Access the application in your browser:
- **Frontend App**: `http://localhost:4200`
- **Swagger API Docs**: `http://localhost:8000/api/docs/`

**Test Accounts (created by seed_admin):**
- Admin: `admin` / `admin123!@#`
- Agent: `agent1` / `agent123!@#`
- Employee: `employee1` / `employee123!@#`
