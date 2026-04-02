<div align="center">

# 🏠 PropIntel
### Property Intelligence Platform — Bangalore

![PropIntel Banner](screenshots/dashboard.png)

> A production-ready full-stack property sales platform for Bangalore, enhanced with an end-to-end Machine Learning pipeline that auto-classifies every property into **Budget**, **Mid-range**, or **Luxury** using **K-Means Clustering** — integrated directly into the backend so predictions happen silently on every new listing.

![Python](https://img.shields.io/badge/Python-3.12-blue?style=flat-square&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.135-green?style=flat-square&logo=fastapi)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue?style=flat-square&logo=postgresql)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.8-orange?style=flat-square&logo=scikit-learn)
![Streamlit](https://img.shields.io/badge/Streamlit-1.55-red?style=flat-square&logo=streamlit)
![Render](https://img.shields.io/badge/Deployed-Render-purple?style=flat-square)

</div>

---

## 📌 What is PropIntel?

PropIntel is a **property sales intelligence platform** focused on the Bangalore real estate market. Buyers can browse listings, express purchase interest, and track their enquiry status. Admins manage listings, confirm or reject buyer enquiries, and view ML-powered analytics.

What makes it unique — every time an admin adds a new property, the **K-Means ML model automatically predicts** whether it is Budget, Mid-range, or Luxury based on price, area, bedrooms, and location. No manual tagging needed.

---

## 🎯 Key Highlights

| Area | What was built |
|---|---|
| **Backend** | Production-grade REST API with FastAPI, layered architecture |
| **Database** | PostgreSQL with SQLAlchemy ORM, 3 relational tables |
| **Auth** | JWT-based authentication with Role-Based Access Control |
| **ML Pipeline** | End-to-end K-Means clustering on 13,320 real Bangalore listings |
| **Feature Engineering** | Location scoring, sqft parsing, StandardScaler normalization |
| **ML Serving** | Model loaded once at startup, zero-latency real-time predictions |
| **Frontend** | Streamlit dashboard with admin panel, filters, charts |
| **Deployment** | Render with PostgreSQL and render.yaml blueprint |

---

## 🔧 Tech Stack

```
Backend       FastAPI (Python)
Database      PostgreSQL + SQLAlchemy ORM
Auth          JWT (python-jose + passlib bcrypt)
ML            scikit-learn — K-Means Clustering
Data          pandas, numpy, matplotlib
Model Saving  joblib (.pkl files)
Frontend      Streamlit
Deployment    Render
```

---

## 📁 Project Structure

```
PropIntel/
├── app/
│   ├── main.py                    # FastAPI entry point, lifespan events
│   ├── core/
│   │   ├── config.py              # Settings from .env (pydantic-settings)
│   │   └── security.py            # JWT creation, decoding, bcrypt hashing
│   ├── database/
│   │   └── db.py                  # SQLAlchemy engine, SessionLocal, Base
│   ├── models/
│   │   ├── user.py                # Users ORM model
│   │   ├── apartment.py           # Apartments ORM model
│   │   └── booking.py             # Bookings ORM model
│   ├── schemas/
│   │   ├── user.py                # Pydantic request/response schemas
│   │   ├── apartment.py           # ApartmentCreate, ApartmentOut, filters
│   │   └── booking.py             # BookingCreate, BookingOut
│   ├── routes/
│   │   ├── auth.py                # POST /register, POST /login
│   │   ├── apartments.py          # GET /apartments, GET /apartments/{id}
│   │   ├── bookings.py            # POST /book/{id}, GET /my-bookings
│   │   └── admin.py               # All /admin/* routes
│   ├── services/
│   │   ├── auth_service.py        # Register, login, JWT dependency
│   │   ├── apartment_service.py   # CRUD + ML integration
│   │   └── booking_service.py     # Booking logic, approve/reject
│   └── ml/
│       ├── train.py               # Full K-Means training pipeline
│       ├── predictor.py           # Load model, predict apartment type
│       └── models/                # Saved .pkl files
├── screenshots/                   # UI screenshots for README
├── dataset/                       # Kaggle CSV goes here
├── streamlit_app.py               # Streamlit frontend
├── create_admin.py                # One-time admin user creation
├── requirements.txt
├── Procfile
├── render.yaml
└── .env.example
```

---

## 🖥️ Streamlit Frontend — Screenshots

### 🔐 Login & Register
![Login Page](screenshots/login.png)

### 🏘️ Browse Properties
![Dashboard](screenshots/dashboard.png)

### 📋 My Bookings
![Bookings](screenshots/bookings.png)

### 🔧 Admin Panel
![Admin Panel](screenshots/admin.png)

### 📊 ML Insights Dashboard
![ML Insights](screenshots/insights.png)

---

## 🤖 Machine Learning — Deep Dive

### Problem Statement
The Kaggle Bengaluru House Price Dataset has no pre-defined Budget or Luxury labels. We need to discover natural groupings in the data — making this a perfect **unsupervised learning** problem.

### Dataset
- **Source:** [Kaggle — Bengaluru House Price Data](https://www.kaggle.com/datasets/amitabhajoy/bengaluru-house-price-data)
- **Size:** 13,320 records, 9 columns
- **Key columns used:** price, total_sqft, size, location

### Feature Engineering

Raw data is messy — we engineered meaningful features:

| Raw Column | Problem | Solution |
|---|---|---|
| total_sqft | Values like "1000-1200" range strings | Parsed to average: (1000+1200)/2 = 1100 |
| size | Text like "3 BHK" | Extracted integer: "3 BHK" → 3 |
| location | 500+ unique strings | Mapped to location_score 1-5 by area premium |
| price | Sale price in lakhs | Used after outlier removal 5th-95th percentile |

**Location Score Mapping:**
```
Koramangala, Indiranagar  → 5  (premium)
Whitefield, Hebbal        → 4  (established)
Marathahalli, JP Nagar    → 3  (mid)
KR Puram, Hennur          → 2  (developing)
```

### ML Pipeline

```
Raw CSV (13,320 rows)
        ↓
Data Cleaning
  - Drop nulls
  - Parse sqft ranges  e.g. "1000-1200" → 1100.0
  - Extract bedroom count  "3 BHK" → 3
  - Remove price outliers  5th-95th percentile
        ↓
Feature Selection
  [price, area, bedrooms, location_score]
        ↓
StandardScaler
  - Normalize all features to mean=0, std=1
  - Prevents price from dominating Euclidean distance
        ↓
Elbow Method  k=2 to k=10
  - WCSS plotted vs k
  - Inflection confirmed at k=3
        ↓
K-Means Clustering  k=3, random_state=42
  - Silhouette Score: 0.47
        ↓
Cluster to Label Mapping  by median price
  - Lowest median  → Budget
  - Middle median  → Mid-range
  - Highest median → Luxury
        ↓
Persist with joblib
  - kmeans_model.pkl
  - scaler.pkl
  - cluster_labels.pkl
```

### Elbow Method Plot


*The elbow method confirms k=3 as the optimal number of clusters — the point where adding more clusters gives diminishing returns on WCSS reduction.*

### Why K-Means?
- **No labelled data** — the dataset has no Budget/Luxury column, ruling out supervised learning
- **Natural clusters exist** — Bangalore properties cluster naturally by price, area, and location
- **Interpretable** — clusters map directly to real business tiers
- **Fast inference** — single predict() call, sub-millisecond latency

### Why StandardScaler?
Price ranges ₹10L to ₹500L. Area ranges 500 to 5000 sqft. Bedrooms range 1 to 6. Without scaling, **price dominates the Euclidean distance** and the model ignores area and bedrooms. StandardScaler normalizes all features to mean=0, std=1 — giving each feature equal weight.

### Silhouette Score
**Score: ~0.47** — ranges from -1 to 1. Higher means better defined clusters. 0.47 is acceptable for real-world housing data which has natural overlap between price segments.

### Model Serving in Production
```python
# Loaded ONCE at server startup — not on every request
@asynccontextmanager
async def lifespan(app):
    load_model()   # loads .pkl files into memory
    yield

# Called on every new property creation
predicted_type = predict_apartment_type(
    price=data.price,
    area=data.area,
    bedrooms=data.bedrooms,
    location_score=data.location_score
)
```
**Load once, predict many** — standard production ML serving pattern. Avoids 200ms model loading overhead on every API request.

---

## 🔐 Authentication and Authorization

### JWT Flow
```
POST /login
    ↓
Verify email + bcrypt password hash
    ↓
Create JWT token  payload: email + role + expiry
    ↓
Client sends token in Authorization header
    ↓
Protected routes decode token via Depends(get_current_user)
    ↓
Admin routes additionally verify role == "admin"
```

### Role-Based Access Control
```
User role   → browse properties, filter, book, view own enquiries
Admin role  → add/edit/delete listings, approve/reject bookings, ML insights
```

Passwords hashed using **bcrypt** via passlib — industry standard, one-way, salted automatically.

---

## 🗄️ Database Design

### Entity Relationship
```
Users (1) ────────< Bookings (M) >──────── (1) Apartments
```

### Tables

**Users**
| Column | Type | Notes |
|---|---|---|
| id | Integer PK | Auto increment |
| email | String UNIQUE | Indexed |
| hashed_password | String | bcrypt hash |
| role | String | user or admin |
| is_active | Boolean | Default true |

**Apartments**
| Column | Type | Notes |
|---|---|---|
| id | Integer PK | Auto increment |
| title | String | Listing name |
| price | Float | In lakhs |
| area | Float | Sq ft |
| bedrooms | Integer | Count |
| location | String | Bangalore area |
| location_score | Integer | 1-5 ML feature |
| amenities_score | Integer | 1-5 |
| apartment_type | String | Set by ML model automatically |

**Bookings**
| Column | Type | Notes |
|---|---|---|
| id | Integer PK | Auto increment |
| user_id | Integer FK | References Users.id |
| apartment_id | Integer FK | References Apartments.id |
| status | String | pending / accepted / rejected |

---

## 📡 API Endpoints

### Authentication
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | /register | None | Register new user |
| POST | /login | None | Login and get JWT token |

### User Endpoints (JWT required)
| Method | Endpoint | Description |
|---|---|---|
| GET | /apartments | List with filters and pagination |
| GET | /apartments/{id} | Single property details |
| POST | /book/{apartment_id} | Express purchase interest |
| GET | /my-bookings | View own enquiries and status |

**Filter examples:**
```
GET /apartments?apartment_type=Luxury
GET /apartments?min_price=50&max_price=200&location=Whitefield
GET /apartments?page=2&page_size=10
```

### Admin Endpoints (JWT + admin role required)
| Method | Endpoint | Description |
|---|---|---|
| POST | /admin/apartment | Add listing — ML auto-classifies |
| PUT | /admin/apartment/{id} | Update listing |
| DELETE | /admin/apartment/{id} | Remove listing |
| GET | /admin/bookings | All enquiries across all users |
| POST | /admin/booking/{id}/approve | Confirm enquiry |
| POST | /admin/booking/{id}/reject | Reject enquiry |
| GET | /admin/insights | ML analytics and tier breakdown |

---

## 🚀 Local Setup — Step by Step

### 1. Clone the repo
```bash
git clone https://github.com/shiwaniraj203/PropIntel.git
cd PropIntel
```

### 2. Create virtual environment
```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup environment variables
```bash
copy .env.example .env       # Windows
cp .env.example .env         # Mac/Linux
```

Edit `.env`:
```
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/propintel
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### 5. Create PostgreSQL database
```sql
CREATE DATABASE propintel;
```

### 6. Download Kaggle dataset
Go to https://www.kaggle.com/datasets/amitabhajoy/bengaluru-house-price-data
Place `Bengaluru_House_Data.csv` inside the `dataset/` folder.

### 7. Train ML model — once only
```bash
python -m app.ml.train
```

### 8. Create admin user — once only
```bash
python create_admin.py
```

### 9. Start backend — Terminal 1
```bash
uvicorn app.main:app --reload
```

### 10. Start frontend — Terminal 2
```bash
streamlit run streamlit_app.py
```

### Access
| Interface | URL |
|---|---|
| Streamlit UI | http://localhost:8501 |
| Swagger API Docs | http://127.0.0.1:8000/docs |

```
Admin → admin@propintel.com / admin123
```

---

## 👤 Author

**Shiwani Raj**
[GitHub](https://github.com/shiwaniraj203)