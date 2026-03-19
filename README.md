# GigShield — AI-Powered Insurance Platform for India's Gig Workers

An AI-powered parametric insurance platform designed to protect India's gig economy workers (Zomato, Swiggy, Zepto, Amazon Flex, Dunzo, Blinkit, etc.) from **income loss** caused by external disruptions — extreme weather, pollution, social events, and more.

---

## What It Does

**GigShield** automatically detects disruptions and compensates gig workers when they can't earn income due to:

- 🌡️ **Extreme Heat** (42°C+) — Unsafe to deliver outdoors
- 🌧️ **Heavy Rain & Floods** — Roads/areas become inaccessible
- 🌫️ **Severe Pollution** (AQI 300+) — Health hazard for outdoor workers
- 🌀 **Cyclones & Storms** — Platform shutdowns, unsafe conditions
- 🌁 **Dense Fog** — Low visibility, accident risk
- 🚫 **Curfews & Strikes** — Government-imposed restrictions
- 🏗️ **Zone Closures** — Infrastructure issues blocking areas

> **NOT covered:** Health insurance, life insurance, accidents, vehicle repairs

---

## Key Features

### AI Risk Assessment Engine
- City-specific risk profiling (15 Indian cities)
- Platform-specific exposure analysis (10 platforms)
- Vehicle type, experience, and work pattern factors
- Dynamic composite scoring with weighted factors

### Parametric Automation
- Real-time weather monitoring via API/simulation
- Automatic threshold-based trigger detection
- Zero-touch claim initiation when disruptions hit
- Instant payout via UPI simulation

### Fraud Detection AI
- 6 fraud signal detection (timing, frequency, location, severity, pattern, duplicate)
- Weighted scoring with configurable thresholds
- Human-readable fraud flag generation
- Automatic claim blocking for high-risk submissions

### Weekly Pricing Model
- Premiums: ₹29 — ₹149/week (AI-personalized)
- Max Weekly Payout: up to ₹2,500
- Loyalty discounts (up to 20% at 1 year)
- Claims surcharge for frequent claimants

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Python 3.10+, FastAPI 0.104, Uvicorn |
| **Database** | SQLAlchemy 2.0 + SQLite |
| **AI/ML** | Custom risk/fraud engines (NumPy, scikit-learn) |
| **Auth** | JWT (python-jose), bcrypt (passlib) |
| **Frontend** | React 18, Vite 5, Tailwind CSS 3 |
| **Charts** | Recharts |
| **Icons** | Lucide React |
| **HTTP** | Axios |

---

## Project Structure

```
AI-Powered Insurance/
├── backend/
│   ├── main.py                 # FastAPI app with seed data
│   ├── config.py               # Configuration & thresholds
│   ├── requirements.txt        # Python dependencies
│   ├── models/
│   │   └── database.py         # SQLAlchemy ORM models (7 tables)
│   ├── ml/
│   │   ├── risk_model.py       # AI risk assessment engine
│   │   ├── fraud_detector.py   # Fraud detection engine
│   │   └── disruption_predictor.py  # Disruption forecasting
│   ├── services/
│   │   ├── weather_service.py  # Weather API + mock data
│   │   ├── premium_calculator.py   # Dynamic premium pricing
│   │   ├── trigger_monitor.py  # Parametric trigger detection
│   │   └── payout_service.py   # UPI payout simulation
│   └── routers/
│       ├── workers.py          # Worker registration & profiles
│       ├── policies.py         # Policy CRUD & renewal
│       ├── claims.py           # Claim submission & processing
│       ├── triggers.py         # Weather & trigger monitoring
│       └── analytics.py        # Dashboard & analytics
├── frontend/
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── index.html
│   └── src/
│       ├── main.jsx            # React entry
│       ├── App.jsx             # Router & auth
│       ├── index.css           # Tailwind + custom styles
│       ├── services/
│       │   └── api.js          # Axios API client
│       ├── components/
│       │   └── Sidebar.jsx     # Navigation sidebar
│       └── pages/
│           ├── LandingPage.jsx      # Marketing/login page
│           ├── Onboarding.jsx       # Worker registration flow
│           ├── Dashboard.jsx        # Worker home dashboard
│           ├── WorkerProfile.jsx    # Profile + risk assessment
│           ├── PolicyManager.jsx    # Policy creation & management
│           ├── ClaimsPage.jsx       # Claims listing & submission
│           ├── WeatherMonitor.jsx   # Real-time weather monitoring
│           ├── AnalyticsDashboard.jsx  # Charts & KPIs
│           └── FraudCenter.jsx      # Fraud detection center
└── README.md
```

---

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- npm or yarn

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Start the API server
uvicorn main:app --reload --port 8000
```

The backend will:
- Create SQLite database (`gigshield.db`)
- Seed 20 demo workers across Indian cities
- Seed 100 policies (5 per worker)
- Seed ~40 claims with fraud scoring
- Seed 15 disruption events

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

### 3. Open the App

Visit **http://localhost:5173**

**Demo Login:**
- Phone: `9876543210`
- Password: `demo123`

---

## API Endpoints

### Workers
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/workers/register` | Register new worker |
| POST | `/api/workers/login` | Login with phone/password |
| GET | `/api/workers/{id}` | Get worker profile |
| PUT | `/api/workers/{id}` | Update worker details |
| GET | `/api/workers/{id}/premium-quote` | Get AI premium quote |
| GET | `/api/workers/{id}/risk-assessment` | Get risk assessment |
| GET | `/api/workers/platforms/list` | Get supported platforms/cities |

### Policies
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/policies/create` | Create new policy |
| GET | `/api/policies/worker/{id}` | Get worker's policies |
| GET | `/api/policies/{id}` | Get policy details |
| POST | `/api/policies/{id}/renew` | Renew policy |

### Claims
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/claims/submit` | Submit manual claim |
| GET | `/api/claims/worker/{id}` | Get worker's claims |
| GET | `/api/claims/{id}` | Get claim details |
| POST | `/api/claims/{id}/process` | Process (auto) claim |
| GET | `/api/claims/all` | Get all claims (admin) |

### Triggers & Weather
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/triggers/weather/{city}` | Get current weather |
| POST | `/api/triggers/check-all` | Check all cities for triggers |
| GET | `/api/triggers/predictions/{city}` | 7-day disruption forecast |
| GET | `/api/triggers/active` | Get active disruptions |

### Analytics
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/analytics/dashboard` | Full dashboard stats |
| GET | `/api/analytics/cities` | City-level analytics |
| GET | `/api/analytics/fraud-stats` | Fraud detection stats |

---

## Platform Screen Guide

| Screen | Purpose |
|--------|---------|
| **Landing Page** | Marketing page with login for unauthenticated users |
| **Onboarding** | 4-step worker registration flow |
| **Dashboard** | Home with active policy, weather, claims summary |
| **Worker Profile** | Profile management + AI risk assessment donut chart |
| **Policy Manager** | Create/view policies with AI premium quotes |
| **Claims** | View claims, submit manual claims, track payouts |
| **Weather Monitor** | Real-time weather for 15 cities with trigger thresholds |
| **Analytics** | Recharts dashboard — trends, distributions, city data |
| **Fraud Center** | Fraud scoring distribution, flagged claims review |

---

## Coverage Details

### Disruption Thresholds (Parametric Triggers)
| Disruption | Threshold | Auto-Trigger |
|-----------|-----------|:------------:|
| Extreme Heat | ≥ 42°C | ✅ |
| Heavy Rain | ≥ 50 mm/hr | ✅ |
| Severe Pollution | AQI ≥ 300 | ✅ |
| High Wind/Cyclone | ≥ 60 km/h | ✅ |
| Dense Fog | Visibility < 500m | ✅ |
| Social Unrest | Manual report | Manual |
| Zone Closure | Manual report | Manual |

### Supported Cities (15)
Mumbai, Delhi, Bangalore, Hyderabad, Chennai, Kolkata, Pune, Ahmedabad, Jaipur, Lucknow, Chandigarh, Bhopal, Kochi, Guwahati, Vizag

### Supported Platforms (10)
Zomato, Swiggy, Zepto, Amazon Flex, Dunzo, Blinkit, BigBasket, Flipkart, Porter, Rapido

---

## Vercel Deployment (Frontend)

This repository now includes a root `vercel.json` configured for monorepo deployment:

- Install command: `npm install --prefix frontend`
- Build command: `npm run build --prefix frontend`
- Output directory: `frontend/dist`
- SPA rewrite: all routes -> `index.html`

### Required Environment Variable in Vercel

Set this in Project Settings -> Environment Variables:

- `VITE_API_BASE_URL` = your deployed backend base URL ending in `/api`
- Example: `https://your-backend-domain.com/api`

Notes:

- Do not add a trailing slash after `/api`.
- Vite dev proxy (`/api` -> `localhost:8000`) works only locally; production must use `VITE_API_BASE_URL`.
- Reference file: `frontend/.env.example`

---

## License

Hackathon demo project — not actual insurance.
