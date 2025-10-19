# 🧭 **Scope: Oncall Scheduler (Django + React)**

**Tech Stack:** Django REST Framework + React + PostgreSQL + Redis + Celery  
**Goal:** Build a **monthly on-call scheduler** ensuring exactly **one member per day per team**, with fairness, rest-gap checks, swaps, and alerts.

---

## 📁 **Project Structure**

```
oncall-scheduler/
├── backend/
│   ├── config/
│   ├── apps/
│   │   ├── users/             # Auth, roles (admin/member)
│   │   ├── organizations/     # Org creation, membership
│   │   ├── teams/             # Team + member models
│   │   ├── availability/      # Hard unavailability (PTO)
│   │   ├── scheduling/        # Monthly slot generation + GreedyFairnessSchedulerService
│   │   ├── swaps/             # Swap requests and approvals
│   │   ├── alerts/            # Coverage checks and alerts
│   │   └── audit/             # Optional logs for overrides
│   ├── requirements.txt
│   ├── Dockerfile
│   └── docker-compose.yml
```

---

## 🧩 **Database Schema (Cleaned)**

### USERS
- id (PK)
- email (unique)
- name
- timezone
- role (admin/member)
- org_id (FK → Organization)
- created_at

**Rules:**
- Admin auto-creates one organization.  
- Members can only join one organization via invite.

---

### ORGANIZATIONS
- id (UUID PK)
- name
- admin (FK → User)
- created_at

---

### TEAMS
- id (UUID PK)
- organization (FK → Organization)
- name
- created_at

---

### MEMBERS
- id (UUID PK)
- user (FK → User)
- team (FK → Team)
- role (member/manager)
- monthly_cap_days (int)
- rest_gap_hours (int)
- skills (JSON)

---

### AVAILABILITY_BLOCKS
- id (UUID PK)
- member (FK → Member)
- start
- end
- reason (text)
- hard (boolean)

---

### SLOTS
- id (UUID PK)
- team (FK → Team)
- start (date)
- end (date)
- is_holiday (boolean)
- index (1–31)

---

### ASSIGNMENTS
- id (UUID PK)
- slot (OneToOne → Slot)
- member (FK → Member)
- status (assigned/pending_swap/forced)
- created_at

---

### SWAP_REQUESTS
- id (UUID PK)
- slot (FK → Slot)
- requester (FK → Member)
- target (FK → Member)
- status (pending/accepted/rejected/expired)
- created_at
- resolved_at

---

### ALERTS
- id (UUID PK)
- team (FK → Team)
- slot (FK → Slot)
- message (text)
- resolved (boolean)

---

## 🔗 **Key API Endpoints**

### AUTH & ORG
```
POST /api/auth/signup/
POST /api/auth/login/
POST /api/orgs/
POST /api/orgs/{org_id}/invite/
POST /api/orgs/{org_id}/accept/
GET  /api/orgs/{org_id}/teams/
POST /api/orgs/{org_id}/teams/
```

### MEMBERS & AVAILABILITY
```
GET  /api/teams/{team_id}/members/
POST /api/members/{id}/availability/
GET  /api/members/{id}/availability/
```

### MONTHLY SCHEDULING (Greedy Fairness)
```
POST /api/teams/{team_id}/slots/generate-month/
POST /api/teams/{team_id}/roster/auto/
GET  /api/teams/{team_id}/coverage/
POST /api/slots/{slot_id}/autofill/
```

### SWAPS
```
POST /api/swaps/
POST /api/swaps/{id}/accept/
POST /api/swaps/{id}/reject/
```

### ALERTS
```
GET  /api/alerts/?team_id=...
POST /api/alerts/{id}/resolve/
```

---

## 🧭 **Project Phases**

### Phase 1 — Setup & Core Models
- Setup Django + DRF + PostgreSQL + Redis.  
- Create models for User, Org, Team, Member, and Slot.  
- Configure Docker and migrations.

### Phase 2 — Auth & Organization
- Role-based signup/login.  
- Admin auto-creates an organization; members join via invite.

### Phase 3 — Availability & Slots
- Add APIs to mark unavailability.  
- Generate one slot per day for the month.

### Phase 4 — Greedy Fairness Scheduler
- Implement **GreedyFairnessSchedulerService**.  
- Assign one member/day ensuring fair load distribution.  
- Respect unavailability and rest gaps.

### Phase 5 — Swaps & Alerts
- Add swap request + validation flow.  
- Generate alerts for unfilled slots.

### Phase 6 — Coverage View & UI
- React + Tailwind UI for calendar view.  
- Green (filled), red (unfilled) slots.  
- Optional CSV export.

---

## ⚙️ **Greedy Fairness Scheduling Logic**

```python
eligible = [
    m for m in members 
    if not Availability.objects.filter(
        member=m, hard=True, start__lte=slot.start, end__gte=slot.end
    ).exists()
]

eligible.sort(key=lambda m: m.get_assigned_days_count_for_month(year, month))
chosen = eligible[0] if eligible else None

if chosen:
    Assignment.objects.create(slot=slot, member=chosen)
```

**Key Behavior:**
- Fair day distribution among members.  
- Honors unavailability + rest gaps.  
- Creates alert for uncovered days.  
- Uses Redis lock to prevent race conflicts.

---

## ✅ **Expected Deliverables**

- One org per admin, one membership per member.  
- Monthly on-call rotation (1/day).  
- Fair assignment system (Greedy Heuristic).  
- Swap + alert system.  
- React UI + Tailwind calendar.  
- Dockerized backend and frontend.