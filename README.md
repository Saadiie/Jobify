# Job Board API

A Django REST Framework project covering core backend concepts.

## Concepts Covered

| Concept | Where |
|---|---|
| N+1 Problem + Fix | `jobs/views.py` — `select_related`, `prefetch_related` |
| M2M Manual Through Table | `jobs/models.py` — `JobSkill` (level, is_required) |
| CORS & ALLOWED_HOSTS | `config/settings.py` |
| Custom Permission Classes | `jobs/permissions.py` |
| JWT + Session Auth | `config/settings.py` + `accounts/views.py` |
| ORM Queries | `jobs/views.py` — `orm_demo` endpoint |
| Custom Filters | `jobs/filters.py` |

## Setup

```bash
pip install -r requirements.txt
python manage.py migrate
python seed.py          # Load sample data
python manage.py runserver
```

## API Endpoints

### Auth
| Method | URL | Description |
|---|---|---|
| POST | `/api/auth/register/` | Register (role: employer or job_seeker) |
| POST | `/api/auth/login/jwt/` | Get JWT tokens |
| POST | `/api/auth/login/jwt/refresh/` | Refresh JWT |
| POST | `/api/auth/login/session/` | Session login |
| GET  | `/api/auth/me/` | Current user |

### Jobs
| Method | URL | Permission |
|---|---|---|
| GET | `/api/jobs/` | Public |
| GET | `/api/jobs/<id>/` | Public |
| POST | `/api/jobs/create/` | Employer only |
| PUT/PATCH | `/api/jobs/<id>/edit/` | Owner only |
| DELETE | `/api/jobs/<id>/edit/` | Owner only |

### Filters
```
GET /api/jobs/?skill=Python&level=senior&job_type=remote&location=Lahore
GET /api/applications/?status=pending
```

### Applications
| Method | URL | Permission |
|---|---|---|
| POST | `/api/jobs/<id>/apply/` | Job Seeker only |
| GET | `/api/jobs/<id>/applications/` | Employer only |
| GET | `/api/my-applications/` | Authenticated |
| PATCH | `/api/applications/<id>/status/` | Employer only |

### Learning
```
GET /api/orm-demo/    ← All ORM queries explained in one response
```

## JWT Usage
```bash
# Login
curl -X POST /api/auth/login/jwt/ -d '{"username":"employer1","password":"pass1234"}'

# Use token
curl /api/jobs/ -H "Authorization: Bearer <access_token>"
```

## Models

```
User (role: employer | job_seeker)
  └── Company (OneToOne)
        └── Job (FK: company)
              └── JobSkill (through table: Job ↔ Skill)
                    └── Skill
Application (FK: job + applicant)

```
```
