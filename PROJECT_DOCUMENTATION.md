# Government Service Center Queue Management System

## Project Overview
Digital queue management system for government service centers with:
- Mobile app for citizen check-in and queue tracking
- Dashboard for service counter staff
- Flask backend with SQLite database
- Multi-center support (MVP focuses on single center)

## Implemented Features
### Core Functionality
- Remote check-in with ticket assignment
- Counter staff dashboard for customer management
- Real-time queue status updates
- Concurrency control with per-center locking

### API Endpoints
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/<center>/checkin` | POST | Register new customer with ticket |
| `/api/<center>/call_next/<counter_name>` | PATCH | Call next customer to counter |
| `/api/<center>/serve/<ticket>/<counter_name>` | PATCH | Mark customer as served |
| `/api/<center>/queue` | GET | Get current queue status |

### Database Schema
```sql
CREATE TABLE customers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    age INTEGER,
    service TEXT,
    health_issues BOOLEAN,
    checkin_time DATETIME,
    ticket_number INTEGER,
    center TEXT,
    assigned_counter TEXT,
    status TEXT CHECK(status IN ('waiting', 'in_progress', 'served'))
);
```

## Roadmap to Completion
1. **Priority Queue System (By 2025-10-01)**
   - Implement rule-based prioritization for elderly/medical needs
   - Develop dynamic counter assignment logic

2. **Mobile App Integration (By 2025-11-15)**
   - Estimated wait time calculation API
   - Live queue position tracking

3. **Service Dashboard UI (By 2025-12-01)**
   - Real-time counter status display
   - Customer call history tracking

4. **Testing & Deployment (By 2026-01-15)**
   - Load testing with Locust
   - AWS EC2 deployment setup

## Technical Stack
- **Backend**: Flask 2.0.3
- **Database**: SQLite 3.35+
- **Concurrency**: Threading locks per service center
- **API Format**: JSON REST
