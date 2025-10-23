# OnCall Scheduler — Hackathon Build  

> Built in **24 hours** for the **Hackathon organized by KubeNine and Brototype**.  
> A full-stack **on-call scheduling system** with fair-duty rotation, auto-schedular, swap requests, and real-time coverage — powered by **Django REST Framework + React + Tailwind + Redis**.

[![Built with Cookiecutter Django](https://img.shields.io/badge/built%20with-Cookiecutter%20Django-ff69b4.svg?logo=cookiecutter)](https://github.com/cookiecutter/cookiecutter-django/)
[![Black code style](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/ambv/black)

## Overview

The **OnCall Scheduler** helps teams manage fair and automated on-call rotations.  
It ensures every team member gets an equal number of duty days each month, respecting their unavailability and rest periods.  

### Tech Stack
- **Backend:** Django REST Framework (DRF), Celery, Redis, PostgreSQL  
- **Frontend:** React + Tailwind CSS (`on_call_hackathon_frontend/`)  
- **Containerization:** Docker Compose  
- **Algorithm:** Greedy Fairness Scheduler for equal workload distribution  

---

## Project Structure

```
oncall-scheduler/
├── config              # Django backend base and settings
├── hirethon_template/              # Django backend (API + business logic)
│   ├── scheduling/             # Core scheduling logic + GreedyFairnessSchedulerService
│   ├── teams/                  # Member and team management
│   ├── availability/           # Unavailability handling
│   ├── alerts/                 # Missing coverage alerts
│   └── ...
│
├── on_call_hackathon_frontend/     # React + Tailwind UI for calendar & roster view
│   ├── components/
│   ├── pages/
│   ├── api/
│   └── ...
│
├── docker-compose.yml
└── README.md
```

---

## ⚙️ Backend Setup (Django)

### Create and Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Create a Superuser
```bash
python manage.py createsuperuser
```

### Run Celery Worker
```bash
cd hirethon_template
celery -A config.celery_app worker -l info
```

### Run Development Server
```bash
python manage.py runserver
```

---

## 💻 Frontend Setup (React)

The frontend lives inside the folder:
```
on_call_hackathon_frontend/
```

To run it:
```bash
cd on_call_hackathon_frontend
npm install
npm run dev
```

This launches a **React + Tailwind dashboard** with a monthly calendar view, showing each on-call slot as:
- **Green** → covered  
- **Red** → unassigned  

---

## 🧠 Algorithm: Greedy Fairness Scheduler

Implemented in  
`hirethon_template/scheduling/services.py → GreedyFairnessSchedulerService`

**Purpose:**  
Ensures each team member gets an equal number of on-call days while respecting:
- Personal unavailability  
- Minimum rest gaps between shifts  
- Monthly cap on total assignments  

It follows a **greedy assignment** pattern:
1. Fetch eligible members for each day.  
2. Sort them by total assigned days (lowest first).  
3. Assign the next available member.  
4. Create alerts for unfilled slots if needed.

---

## 🧪 Testing

Run all tests with:
```bash
pytest
```

Check coverage:
```bash
coverage run -m pytest
coverage html
open htmlcov/index.html
```

---

## 🐳 Docker Support

Build and run with Docker:
```bash
docker compose up --build
```

To rebuild the base image:
```bash
docker build -t cookiecutter-django-base:latest -f compose/django/Dockerfile.base .
```

This base image contains common dependencies and is used by both local development and production environments.

#### Local Development and Deployment

See detailed [cookiecutter-django Docker documentation](http://cookiecutter-django.readthedocs.io/en/latest/deployment-with-docker.html).
