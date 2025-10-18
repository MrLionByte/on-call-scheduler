# 🧭 **Scope: Oncall Scheduler (Django + React)**

**Tech Stack:** Django REST Framework + React + PostgreSQL + Redis + Celery  
**Goal:** Build a working **monthly auto-roster system** that guarantees exactly **one on-call member per day per team**, with fairness, swaps, and alerts.

---

## 📁 **Project Structure**

```
oncall-scheduler/
├── backend/
│   ├── config/
│   ├── apps/
│   │   ├── users/             # Auth, JWT, roles (admin/member)
│   │   ├── organizations/     # Org creation, membership management
│   │   ├── availability/      # Hard unavailability, preferences
│   │   ├── scheduling/        # Monthly slot generation, fairness engine
│   │   ├── swaps/             # Swap flow logic
│   │   ├── alerts/            # Coverage checks, notifications
│   │   └── audit/             # Manager logs, overrides
│   ├── requirements.txt
│   ├── Dockerfile
│   └── docker-compose.yml
```

---

## 🧩 **Database Schema**

### USERS
- **id**: (Primary key)  
- **email**: CharField(unique) – Login identity  
- **name**: CharField – Full name  
- **timezone**: CharField – Default from browser  
- **role**: Enum(admin, member) – Determines permissions  
- **org_id**: FK(Organization, nullable) – User belongs to one org  
- **created_at**: DateTime  

**Rules:**
- Admins auto-create one organization.  
- Members can only belong to one organization via invite.  
- A user cannot be in multiple organizations.

---

### ORGANIZATIONS
- **id**: UUID (PK)  
- **name**: CharField – Organization name  
- **admin**: FK(User) – Owner (role=admin)  
- **created_at**: DateTime  

**Constraints:**
- One org per admin (unique constraint on `admin`).

---

### TEAMS
- **id**: UUID (PK)  
- **organization**: FK(Organization)  
- **name**: CharField  
- **created_at**: DateTime  

---

### MEMBERS
- **id**: UUID (PK)  
- **user**: FK(User)  
- **team**: FK(Team)  
- **role**: Enum(member, manager)  
- **monthly_cap_days**: Integer – Default auto-balanced  
- **rest_gap_hours**: Integer – Default 24
- **skills**: JSON – Optional tags  

---

### AVAILABILITY_BLOCKS
- **id**: UUID (PK)  
- **member**: FK(Member)  
- **start**: DateTime  
- **end**: DateTime  
- **reason**: Text – PTO / personal  
- **hard**: Boolean – If true, never assign  

---

### SLOTS
- **id**: UUID (PK)  
- **team**: FK(Team)  
- **start**: Date – Day start  
- **end**: Date – Day end  
- **is_holiday**: Boolean  
- **index**: Integer – Day index (1–31)  

---

### ASSIGNMENTS
- **id**: UUID (PK)  
- **slot**: FK(Slot, unique) – One per day  
- **member**: FK(Member)  
- **status**: Enum(assigned, pending_swap, forced)  
- **created_at**: DateTime  

---

### SWAP_REQUESTS
- **id**: UUID (PK)  
- **slot**: FK(Slot)  
- **requester**: FK(Member)  
- **target**: FK(Member)  
- **status**: Enum(pending, accepted, rejected, expired)  
- **created_at**: DateTime  
- **resolved_at**: DateTime  

---

### ALERTS
- **id**: UUID (PK)  
- **team**: FK(Team)  
- **slot**: FK(Slot)  
- **message**: Text – “Unfilled slot”, “Conflict”  
- **resolved**: Boolean  

---

## 🔗 **API Endpoints**

### AUTH & ORG
```
POST /api/auth/signup/                     → Create user (admin/member)
POST /api/auth/login/                      → JWT login
GET  /api/users/me/                        → Profile info
POST /api/orgs/                            → Auto-create org if admin
POST /api/orgs/{org_id}/invite/            → Invite member (admin only)
POST /api/orgs/{org_id}/accept/            → Member accepts invite
GET  /api/orgs/{org_id}/teams/             → List teams
POST /api/orgs/{org_id}/teams/             → Create team
```

### MEMBERS & AVAILABILITY
```
GET  /api/teams/{team_id}/members/         → List members
POST /api/members/{id}/availability/       → Add availability block
GET  /api/members/{id}/availability/       → View blocks
```

### MONTHLY SCHEDULING & AUTO-ROSTER
```
POST /api/teams/{team_id}/slots/generate-month/ → Generate monthly slots
POST /api/teams/{team_id}/roster/auto/          → Auto-assign fair schedule
GET  /api/teams/{team_id}/coverage/             → Coverage view (green/red)
POST /api/slots/{slot_id}/autofill/             → Manager quick assign
```

### SWAPS
```
POST /api/swaps/                           → Create swap request
POST /api/swaps/{id}/accept/               → Accept & validate swap
POST /api/swaps/{id}/reject/               → Decline swap
GET  /api/swaps/?team_id=...               → List swaps for team
```

### ALERTS
```
GET  /api/alerts/?team_id=...              → Fetch unresolved alerts
POST /api/alerts/{id}/resolve/             → Mark resolved
```

### EXPORTS & AUDIT
```
GET  /api/teams/{team_id}/export/csv/      → Download monthly roster as CSV
GET  /api/teams/{team_id}/audit/           → View action logs
```

---

## 🧭 **Project Phases**

### Phase 1 — Setup & Models
- Initialize Django, DRF, PostgreSQL, Redis, Celery.  
- Build all database models and migrations.  
- Setup admin panel.

### Phase 2 — Auth & Organization Logic
- Add signup/login with role selection (admin/member).  
- Admin auto-creates an organization.  
- Members can only join via invite and accept it.

### Phase 3 — Availability & Monthly Slot Generation
- Create APIs for setting unavailability and preferences.  
- Add logic to generate 30/31 daily slots per team.

### Phase 4 — Fair Auto-Roster Algorithm
- Assign one member per day ensuring equal distribution.  
- Exclude unavailable members.  
- Rotate holidays fairly.

### Phase 5 — Swap Flow & Alerts
- Implement swap creation, validation, and acceptance.  
- Add coverage alerts for missing slots.  
- Send email/banner notifications to managers.

### Phase 6 — Coverage View & Export
- Build React calendar/grid with Tailwind.  
- Green for filled days, red for unfilled.  
- Allow CSV/ICS export for schedules.

---

## ⚙️ **Fair Monthly Scheduling Logic**

```python
eligible = members.exclude(
    availability_blocks__overlap=slot
)

fairness = sorted(eligible, key=lambda m: m.assigned_days_count)
chosen = fairness[0]

Assignment.objects.create(slot=slot, member=chosen)
```

**Key Notes:**
- Distributes workdays evenly across all members.  
- Respects PTO, rest gaps, and caps.  
- Creates alerts if no eligible member found.  
- Redis lock ensures no race conflicts.

---

## ✅ **Expected MVP Deliverables**

- Role-based authentication and organization management.  
- One organization per admin, one membership per member.  
- Monthly fair auto-scheduler (1 person/day).  
- Swaps, alerts, and coverage view in UI.  
- Responsive Tailwind-based React interface.  
- Fully Dockerized development environment.