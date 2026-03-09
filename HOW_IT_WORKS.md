# SellerSense AI — How It Works

**Team:** DEKADIA | **Leader:** Karthika Prakash  
**Hackathon:** AI for Bharat — Powered by AWS  
**Tagline:** *"Enterprise AI for Every Indian Seller"*

---

## Table of Contents

1. [What is SellerSense AI?](#1-what-is-sellersense-ai)
2. [Architecture Overview](#2-architecture-overview)
3. [Tech Stack](#3-tech-stack)
4. [Backend Deep-Dive](#4-backend-deep-dive)
   - 4.1 [Application Bootstrapping](#41-application-bootstrapping)
   - 4.2 [Database Schema & Models](#42-database-schema--models)
   - 4.3 [Authentication System](#43-authentication-system)
   - 4.4 [Demand Forecasting Engine](#44-demand-forecasting-engine)
   - 4.5 [Pricing Intelligence Engine](#45-pricing-intelligence-engine)
   - 4.6 [Sentiment Analysis Engine](#46-sentiment-analysis-engine)
   - 4.7 [AI Business Copilot](#47-ai-business-copilot)
   - 4.8 [Analytics & Dashboard API](#48-analytics--dashboard-api)
   - 4.9 [Marketplace Data Sync](#49-marketplace-data-sync)
   - 4.10 [Caching Strategy](#410-caching-strategy)
5. [Frontend Deep-Dive](#5-frontend-deep-dive)
   - 5.1 [Routing & Navigation](#51-routing--navigation)
   - 5.2 [Authentication Flow](#52-authentication-flow)
   - 5.3 [Dashboard Page](#53-dashboard-page)
   - 5.4 [Forecast Page](#54-forecast-page)
   - 5.5 [Pricing Page](#55-pricing-page)
   - 5.6 [Sentiment Page](#56-sentiment-page)
   - 5.7 [Copilot Chat Page](#57-copilot-chat-page)
6. [API Reference](#6-api-reference)
7. [Data Flow Diagrams](#7-data-flow-diagrams)
8. [Seed Data & Demo](#8-seed-data--demo)
9. [Indian Context & Localization](#9-indian-context--localization)
10. [Running the Prototype](#10-running-the-prototype)
11. [Production Roadmap](#11-production-roadmap)

---

## 1. What is SellerSense AI?

SellerSense AI is an **AI-powered copilot** built for Indian MSME (Micro, Small & Medium Enterprise) sellers on marketplaces like **Amazon, Flipkart, and Meesho**. It transforms raw marketplace data into clear, actionable decisions — replacing 10+ hours/week of manual analysis with automated AI intelligence available in **Hindi and English**.

### The Problem

| Pain Point | Impact |
|---|---|
| Unpredictable demand | Stockouts or overstocking → lost revenue |
| Suboptimal pricing | Lower profit margins than competitors |
| Thousands of unread reviews | Missed quality & delivery signals |
| Complex data dashboards | No actionable insight for non-technical sellers |
| Manual analysis overhead | 10+ hours/week lost productivity |

### The Solution — 6 AI Modules

| Module | What It Does |
|---|---|
| 📊 **Analytics Dashboard** | Real-time sales, revenue, and regional performance overview |
| 📈 **Demand Forecasting** | 30/60/90-day sales predictions with confidence intervals |
| 💰 **Pricing Intelligence** | AI-recommended pricing + what-if profit simulator |
| 💬 **Sentiment Analysis** | Bilingual (Hindi+English) review analysis with aspect scoring |
| 🤖 **AI Copilot** | Chat interface — ask questions about your business in plain Hindi or English |
| 🔄 **Data Sync** | Marketplace data integration (Amazon, Flipkart, Meesho) |

---

## 2. Architecture Overview

```
┌──────────────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                                      │
│                                                                          │
│   React 18 + TypeScript + Vite + Tailwind CSS + Recharts                │
│   ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌──────────┐ ┌────────┐         │
│   │Dashboard│ │Forecast │ │ Pricing │ │Sentiment │ │Copilot │         │
│   └────┬────┘ └────┬────┘ └────┬────┘ └────┬─────┘ └───┬────┘         │
│        │           │           │            │            │               │
│        └───────────┴───────────┴────────────┴────────────┘               │
│                               │                                          │
│                    Axios HTTP Client + JWT Bearer                        │
└───────────────────────────────┬──────────────────────────────────────────┘
                                │ REST API (JSON)
┌───────────────────────────────┼──────────────────────────────────────────┐
│                        API LAYER                                         │
│                                                                          │
│   FastAPI (Python) with CORS Middleware                                  │
│   ┌──────┐ ┌────────┐ ┌───────┐ ┌─────────┐ ┌───────┐ ┌──────────┐    │
│   │ Auth │ │Forecast│ │Pricing│ │Sentiment│ │Copilot│ │Analytics │    │
│   │Router│ │ Router │ │Router │ │ Router  │ │Router │ │  Router  │    │
│   └──┬───┘ └───┬────┘ └───┬───┘ └────┬────┘ └──┬────┘ └────┬─────┘    │
│      │         │          │           │          │           │           │
│      └─────────┴──────────┴───────────┴──────────┴───────────┘           │
│                               │                                          │
│                  ┌────────────┼────────────┐                             │
│                  ▼            ▼            ▼                             │
│            ┌──────────┐ ┌─────────┐ ┌──────────────┐                    │
│            │ SQLite / │ │ Redis / │ │ Auth Service │                    │
│            │PostgreSQL│ │ Memory  │ │ (JWT+bcrypt) │                    │
│            └──────────┘ └─────────┘ └──────────────┘                    │
│                                                                          │
│                     DATA & ML LAYER                                      │
│   ┌───────────────┐ ┌────────────────┐ ┌─────────────────────┐         │
│   │  Statistical   │ │  Rule-Based    │ │  Template-Based     │         │
│   │  Forecasting   │ │  Sentiment NLP │ │  Copilot Responses  │         │
│   │  (Prophet opt.)│ │  (Hindi + EN)  │ │  (Hindi + EN)       │         │
│   └───────────────┘ └────────────────┘ └─────────────────────┘         │
└──────────────────────────────────────────────────────────────────────────┘
```

### Request Lifecycle

```
Browser Request
  → Axios interceptor attaches JWT Bearer token
  → FastAPI receives request
  → CORS middleware validates origin
  → Auth dependency decodes JWT → loads user from DB
  → Route handler executes business logic
  → Queries SQLAlchemy ORM → SQLite/PostgreSQL
  → (optional) Checks/stores in Redis/memory cache
  → Returns JSON response
  → Axios interceptor handles 401 → redirect to login
  → React component renders response data
```

---

## 3. Tech Stack

| Layer | Technology | Version | Purpose |
|---|---|---|---|
| **Frontend** | React | 18.x | UI component framework |
| | TypeScript | 5.3 | Type-safe JavaScript |
| | Vite | 5.x | Fast dev server + bundler |
| | Tailwind CSS | 3.4 | Utility-first styling |
| | Recharts | 2.10 | Data visualization (charts) |
| | Lucide React | 0.294 | Icon library |
| | Axios | 1.6 | HTTP client with interceptors |
| | React Router | 6.x | Client-side routing |
| **Backend** | Python | 3.11+ | Application language |
| | FastAPI | 0.115+ | Async web framework |
| | SQLAlchemy | 2.0+ | ORM & database toolkit |
| | Pydantic | 2.5+ | Data validation & schemas |
| | python-jose | 3.3+ | JWT token encoding/decoding |
| | bcrypt | 4.0+ | Password hashing |
| | NumPy | 2.0+ | Numerical computations |
| | Pandas | 2.2+ | Data manipulation |
| **Database** | SQLite | (dev) | Embedded relational database |
| | PostgreSQL | 15 (prod) | Production database |
| **Cache** | In-memory dict | (dev) | Development cache fallback |
| | Redis | 7 (prod) | Production cache (TTL-based) |
| **Infrastructure** | Docker Compose | — | Container orchestration |
| | Uvicorn | 0.30+ | ASGI server with hot-reload |

### Production-Ready Extensions (designed for)

| Service | Purpose |
|---|---|
| AWS SageMaker | Host Prophet/XGBoost/LSTM ensemble models |
| Amazon Bedrock | LLM-powered copilot (Claude 3 Sonnet) |
| AWS RDS | Managed PostgreSQL |
| AWS ElastiCache | Managed Redis |
| AWS S3 | Report storage & data exports |

---

## 4. Backend Deep-Dive

The backend is a **FastAPI application** organized into modular routers, services, and data models.

### 4.1 Application Bootstrapping

**Entry point:** `backend/app/main.py`

```
Startup sequence:
  1. Load settings from environment / .env file (Pydantic Settings)
  2. Create FastAPI app with Swagger docs at /docs
  3. Configure CORS middleware (allows frontend origins)
  4. Auto-create all database tables via SQLAlchemy
  5. Register 7 API routers
  6. Expose root (/) and health (/health) endpoints
```

**Configuration** (`backend/app/config.py`):
- Uses `pydantic-settings` for type-safe configuration
- All settings have sensible defaults for local development
- Production values loaded from `.env` file
- JWT secret, database URL, Redis URL, AWS credentials all configurable

---

### 4.2 Database Schema & Models

**8 tables** managed by SQLAlchemy ORM (`backend/app/models/__init__.py`):

```
┌──────────┐     ┌────────────────────┐     ┌────────────────┐
│  users   │────→│    products         │────→│  sales_data    │
│          │     │                     │     │                │
│ id (PK)  │     │ id (PK)            │     │ id (PK)        │
│ email    │     │ seller_id (FK)     │     │ product_id(FK) │
│ password │     │ sku                │     │ date           │
│ full_name│     │ name               │     │ quantity_sold  │
│ biz_name │     │ category           │     │ revenue        │
│ role     │     │ current_price      │     │ region         │
│ is_active│     │ cost_price         │     │ marketplace    │
│ created  │     │ mrp                │     │ promotions     │
│ updated  │     │ stock_quantity     │     └────────────────┘
└──────────┘     │ marketplace        │
     │           │ image_url          │     ┌────────────────┐
     │           └────────────────────┘────→│   reviews      │
     │                    │                 │                │
     │                    │                 │ id (PK)        │
     │                    │                 │ product_id(FK) │
     │                    │                 │ reviewer_name  │
     │                    │                 │ rating (1-5)   │
     │                    │                 │ text           │
     │                    │                 │ language       │
     │                    │                 │ sentiment      │
     │                    │                 │ aspect_quality │
     │                    │                 │ aspect_delivery│
     │                    │                 │ aspect_package │
     │                    │                 └────────────────┘
     │                    │
     │                    │                 ┌──────────────────┐
     │                    └────────────────→│competitor_prices │
     │                                      │                  │
     │                                      │ competitor_name  │
     │                                      │ competitor_price │
     │                                      │ marketplace      │
     │                                      └──────────────────┘
     │
     │           ┌──────────────────┐       ┌────────────────┐
     └──────────→│marketplace_conns │       │ forecast_results│
     │           │                  │       │                 │
     │           │ marketplace      │       │ product_id (FK) │
     │           │ store_name       │       │ horizon_days    │
     │           │ access_token     │       │ model_used      │
     │           │ last_sync_at     │       │ predictions(JSON)│
     │           └──────────────────┘       │ mape, mae       │
     │                                      └─────────────────┘
     │           ┌──────────────────┐
     └──────────→│   audit_logs     │
                 │                  │
                 │ action           │
                 │ details          │
                 │ ip_address       │
                 └──────────────────┘
```

**Key design decisions:**
- **`UserRole` enum:** `admin`, `manager`, `viewer` — supports role-based access control
- **`SentimentLabel` enum:** `positive`, `neutral`, `negative` — pre-computed on reviews
- **`predictions` field** in `forecast_results` uses JSON type for flexible storage
- **`region` field** on `sales_data` enables geographic analysis across Indian states
- **`language` field** on `reviews` tracks Hindi (`hi`) vs English (`en`) reviews

---

### 4.3 Authentication System

**Files:** `backend/app/services/auth.py`, `backend/app/api/auth.py`

#### Password Security
```
Registration: password → bcrypt.hashpw(password, bcrypt.gensalt()) → stored hash
Login:        password → bcrypt.checkpw(password, stored_hash) → True/False
```
Uses **bcrypt** directly (not passlib) for Python 3.14 compatibility.

#### JWT Token Flow
```
Login Success:
  1. Create payload: { "sub": str(user.id), "exp": now + 60 minutes }
  2. Encode with HS256 algorithm + secret key → JWT string
  3. Return { access_token: "eyJ...", token_type: "bearer", user: {...} }

Every Authenticated Request:
  1. Extract token from "Authorization: Bearer <token>" header
  2. Decode JWT → extract user_id from "sub" claim
  3. Query database for user by ID
  4. Verify user exists and is_active
  5. Inject user object into route handler via FastAPI Depends()
  6. If any step fails → HTTP 401 Unauthorized
```

#### Role-Based Access Control
```python
# Usage in any endpoint:
@router.get("/admin-only")
def admin_endpoint(user = Depends(require_role("admin"))):
    ...  # Only admin users can access

# require_role checks user.role against allowed roles list
# Returns HTTP 403 Forbidden if role doesn't match
```

#### Endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| `POST` | `/auth/login` | No | Authenticate with email + password |
| `POST` | `/auth/register` | No | Create new user account |
| `GET` | `/auth/me` | Yes | Get current authenticated user profile |

---

### 4.4 Demand Forecasting Engine

**File:** `backend/app/api/forecast.py`

This is the **core ML module** — it predicts future sales volume for any product.

#### Algorithm: 3-Tier Forecasting

```
Input: product_id, horizon (7-90 days)

Tier 1 — Facebook Prophet (if installed)
  ├── Fit Prophet model on historical daily sales
  ├── Configure: yearly seasonality + weekly seasonality
  ├── changepoint_prior_scale = 0.05 (smooth trend)
  ├── Generate predictions for `horizon` days
  ├── Calculate MAPE on training data
  └── Return predictions with confidence intervals

Tier 2 — Statistical Ensemble (default fallback)
  ├── Calculate linear trend via numpy.polyfit(degree=1)
  ├── Compute 7-day weekly seasonality pattern
  │     └── For each day-of-week: avg(sales on that day) / overall_avg
  ├── For each future day:
  │     predicted = trend_value × weekday_factor × (1 + random_noise)
  │     lower_bound = predicted - 1.96 × σ × 0.3
  │     upper_bound = predicted + 1.96 × σ × 0.3
  ├── Confidence interval = 95% (z = 1.96)
  └── Estimated MAPE ≈ 12%

Tier 3 — Simple Moving Average (< 14 data points)
  ├── avg = mean of all available sales
  ├── predicted = avg × (1 + uniform_noise(-0.1, 0.1))
  └── Estimated MAPE ≈ 25%
```

#### Mathematical Details

**Linear Trend:**
$$\hat{y}(t) = a \cdot t + b$$
where $a, b$ = `numpy.polyfit(days, quantities, degree=1)`

**Weekly Seasonality:**
$$S_d = \frac{\text{avg sales on weekday } d}{\text{overall daily avg}}$$

**Prediction Formula:**
$$\hat{y}(t) = \text{trend}(t) \times S_{d(t)} \times (1 + \epsilon)$$
where $\epsilon \sim \mathcal{N}(0, 0.05)$

**95% Confidence Interval:**
$$[\hat{y} - 1.96 \cdot \sigma \cdot 0.3, \quad \hat{y} + 1.96 \cdot \sigma \cdot 0.3]$$

#### Caching

- Before computing, checks Redis/memory cache with key `forecast:{product_id}:{horizon}`
- On cache hit → returns instantly (saves ~2-5 seconds)
- On cache miss → computes, stores in cache with **TTL = 6 hours**, persists to `forecast_results` table

#### Endpoint

| Method | Path | Auth | Params | Response |
|---|---|---|---|---|
| `GET` | `/forecast/{product_id}` | Yes | `horizon` (default 30, range 7-90) | `ForecastResponse` with predictions[], accuracy metrics |

---

### 4.5 Pricing Intelligence Engine

**File:** `backend/app/api/pricing.py`

Combines **cost-based pricing**, **market-based pricing**, and **demand elasticity** to recommend optimal prices.

#### Recommendation Algorithm

```
Input: product_id

Step 1 — Gather Data
  ├── Fetch product (current_price, cost_price, mrp)
  ├── Fetch competitor prices from DB
  └── If no competitors → generate 3 mock competitors (±8-15%)

Step 2 — Calculate Components
  ├── Cost-plus price  = cost_price × 1.25  (25% target margin)
  ├── Market price      = avg_competitor_price × 0.98  (2% undercut)
  └── Elasticity score  = random(-1.8, -0.5)  (prototype placeholder)

Step 3 — Weighted Recommendation
  recommended_price = 0.40 × cost_plus + 0.60 × market_price

Step 4 — Apply Constraints
  └── Clamp: cost_price × 1.10 ≤ recommended ≤ mrp

Step 5 — Generate Rationale
  └── Human-readable explanation of the pricing logic
```

#### What-If Simulator

The simulator lets sellers test "what if I change my price to ₹X?" scenarios:

```
Input: product_id, proposed_price

Price Elasticity Model:
  ε = -1.2 (elasticity coefficient)
  
  price_change_pct = (proposed - current) / current × 100
  demand_change_pct = ε × price_change_pct
  
  projected_daily_revenue = current_revenue × (1 + demand_change_pct/100)
                            × (proposed / current)
  
  current_margin  = (current - cost) / current × 100
  projected_margin = (proposed - cost) / proposed × 100
  
  revenue_change_pct = (projected - current_revenue) / current_revenue × 100
  profit_change_pct  = margin_change + revenue_change  (approximate)
```

**Price Elasticity of Demand:**
$$\%\Delta Q = \varepsilon \times \%\Delta P$$
where $\varepsilon = -1.2$ (a 10% price increase → 12% demand decrease)

#### Endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| `GET` | `/pricing/{product_id}/recommendations` | Yes | AI pricing recommendation with competitor analysis |
| `POST` | `/pricing/{product_id}/simulator` | Yes | What-if simulator: proposed price → projected impact |

---

### 4.6 Sentiment Analysis Engine

**File:** `backend/app/api/sentiment.py`

Performs **bilingual (Hindi + English) sentiment analysis** on customer reviews using rule-based NLP.

#### How Sentiment Classification Works

```
Input: review_text, language

Step 1 — Normalize
  └── text.lower()

Step 2 — Keyword Matching
  ├── Positive keywords (EN): great, excellent, amazing, love, perfect,
  │     fantastic, wonderful, best, happy, satisfied, superb, awesome, good
  ├── Positive keywords (HI): अच्छा, शानदार, बढ़िया, मज़ा, प्यार,
  │     खुश, संतुष्ट, उत्कृष्ट, बहुत अच्छा, धन्यवाद
  ├── Negative keywords (EN): bad, terrible, worst, broken, defective,
  │     poor, awful, horrible, disappointed, waste, cheap, damaged, late
  ├── Negative keywords (HI): खराब, बेकार, टूटा, घटिया, निराश,
  │     बकवास, धोखा, गंदा, पैसे बर्बाद, देरी
  └── Count matches: pos_count, neg_count

Step 3 — Classify
  ├── If pos_count > neg_count → POSITIVE
  ├── If neg_count > pos_count → NEGATIVE
  └── Else → NEUTRAL

Step 4 — Confidence Score
  └── score = base(0.6) + 0.1 × max(pos_count, neg_count)
      clamped to [0.0, 0.95]

Step 5 — Aspect Scoring
  ├── Delivery keywords (late, shipping, deliver, delivery, courier,
  │     time, slow, fast, quick, देरी, डिलीवरी, समय)
  │     → aspect_delivery = 0.8 (positive) or 0.3 (negative)
  ├── Quality keywords (quality, material, fabric, build, durable,
  │     गुणवत्ता, मटेरियल, कपड़ा, मजबूत)
  │     → aspect_quality = 0.8 or 0.3
  └── Packaging keywords (packaging, pack, box, wrap, पैकेजिंग, डिब्बा)
      → aspect_packaging = 0.8 or 0.3
```

#### Issue Clustering

Groups negative reviews by issue type based on keyword detection:

```
Issue Categories:
  ├── "Delivery Issues"  — reviews mentioning delivery/shipping/late
  ├── "Quality Issues"   — reviews mentioning quality/material/defective
  ├── "Packaging Issues" — reviews mentioning packaging/box/damaged
  └── "Other Issues"     — negative reviews not matching above categories
```

#### Endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| `GET` | `/sentiment/summary/{seller_id}` | Yes | Aggregated sentiment stats with aspect scores |
| `GET` | `/sentiment/issues/{product_id}` | Yes | Clustered negative issues by category |
| `GET` | `/sentiment/reviews/{product_id}` | Yes | Individual reviews with sentiment labels (up to 100) |

---

### 4.7 AI Business Copilot

**File:** `backend/app/api/copilot.py`

The copilot is a **conversational AI interface** that lets sellers ask business questions in plain Hindi or English.

#### Intent Classification Pipeline

```
User Message: "Why are my sales dropping in Maharashtra?"

Step 1 — Intent Classification (regex pattern matching)
  ┌──────────────────┬───────────────────────────────────────────────┐
  │ Intent           │ Trigger Patterns (EN + Hindi)                 │
  ├──────────────────┼───────────────────────────────────────────────┤
  │ SALES_TREND      │ sales drop/fall, sales gir/kam, revenue down │
  │ FORECAST         │ forecast, predict, bhavishya, agle mahine    │
  │ PRICING          │ price, kimat, daam, competitor, sasta/mehnga │
  │ REVIEWS          │ review, samiksha, complaint, shikayat, rating│
  │ INVENTORY        │ stock, inventory, maal, godown               │
  │ GENERAL          │ help, hello, kya kar, namaste, madad         │
  └──────────────────┴───────────────────────────────────────────────┘

  Match: SALES_TREND (pattern "sales.*drop" matched)

Step 2 — Entity Extraction
  ├── Region: "Maharashtra" (matched from 14 Indian states list)
  ├── Time period: none specified → default 30 days
  └── Language: English (no Devanagari characters detected)

Step 3 — Data Gathering (DB queries specific to intent)
  ├── SALES_TREND → aggregate sales by date, filter by region,
  │     compute trend (last 7 days vs. previous 7 days)
  ├── PRICING → fetch product + competitor prices
  ├── REVIEWS → count positive/neutral/negative distribution
  └── FORECAST → sum recent sales, project forward

Step 4 — Response Generation
  ├── Bilingual response (Hindi for Hindi input, English for English)
  ├── Structured markdown with headers and bullet points
  ├── Data-driven insights injected from Step 3
  ├── Chart data (line charts) for visualization
  └── Actionable recommendations list
```

#### Language Detection

```
For each character in the message:
  If Unicode codepoint is in range U+0900 – U+097F (Devanagari block):
    → Language = Hindi
    → Respond in Hindi

Otherwise:
    → Language = English
    → Respond in English
```

#### Example Interactions

**English:**
```
User: "Show my sales overview"
Bot:  "📊 Sales Performance Overview
       Here's your business performance summary:
       - Total Revenue: ₹61,44,068
       - Total Orders: 75,508
       - Sales Trend: ↗ Upward
       
       📋 Recommendations:
       • Focus on top-performing products
       • Monitor daily trends
       • Consider regional promotions"
```

**Hindi:**
```
User: "Mera Maharashtra mein sales kyun gir raha hai?"
Bot:  "📊 बिक्री प्रदर्शन विश्लेषण
       आपके व्यापार का प्रदर्शन सारांश:
       - कुल राजस्व: ₹61,44,068
       - कुल ऑर्डर: 75,508
       - बिक्री रुझान: बढ़ रहा है
       
       📋 सुझाव:
       • अपने टॉप प्रोडक्ट्स पर फोकस करें
       • दैनिक रुझान मॉनिटर करें
       • Regional promotions पर विचार करें"
```

#### Endpoint

| Method | Path | Auth | Body | Response |
|---|---|---|---|---|
| `POST` | `/copilot/chat` | Yes | `{ "message": "..." }` | `{ reply, intent, charts[], recommendations[] }` |

---

### 4.8 Analytics & Dashboard API

**File:** `backend/app/api/analytics.py`

Provides aggregated business metrics for the dashboard.

#### Dashboard Metrics Computation

```
GET /analytics/dashboard

  1. Total Revenue = SUM(sales_data.revenue) for seller's products
  2. Total Orders  = SUM(sales_data.quantity_sold) for seller's products
  3. Total Products = COUNT(products) where is_active=True
  4. Avg Rating     = AVG(reviews.rating) for seller's products

  5. Revenue Trend (30 days):
     GROUP BY date → SUM(revenue), SUM(quantity_sold)
     Returns array of { date, revenue, orders }

  6. Top Products (top 5):
     GROUP BY product → SUM(revenue), SUM(quantity_sold)
     ORDER BY revenue DESC, LIMIT 5

  7. Regional Breakdown:
     GROUP BY region → SUM(revenue), COUNT(*)
     ORDER BY revenue DESC

  8. Recent Reviews (last 5):
     ORDER BY review_date DESC, LIMIT 5
     Returns { product_id, reviewer, rating, text, sentiment, date }
```

#### Endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| `GET` | `/analytics/dashboard` | Yes | Full dashboard metrics |
| `GET` | `/analytics/products` | Yes | List all active products for the seller |
| `GET` | `/analytics/reports/export` | Yes | Export sales data as CSV (streaming) or JSON |

---

### 4.9 Marketplace Data Sync

**File:** `backend/app/api/datasync.py`

In the prototype, this is a **mock integration** — it simulates connecting to marketplaces and syncing data.

```
POST /datasync/trigger?marketplace=amazon

  1. Check if MarketplaceConnection exists for user + marketplace
  2. If not → create a mock connection (store_name, fake tokens)
  3. Simulate sync delay
  4. Update last_sync_at timestamp
  5. Return { status: "completed", records_synced: 150 }
```

**Production design:** Would use real Amazon SP-API, Flipkart Seller API, and Meesho API connectors.

#### Endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| `POST` | `/datasync/trigger` | Yes | Trigger marketplace sync (mock) |
| `GET` | `/datasync/status` | Yes | Get sync status for all connected marketplaces |

---

### 4.10 Caching Strategy

**File:** `backend/app/cache.py`

```
Production (Redis available):
  ├── Uses Redis with configurable TTL
  ├── Key pattern: "forecast:{product_id}:{horizon}"
  └── TTL: 6 hours for forecast results

Development (Redis unavailable):
  ├── Falls back to FallbackCache (in-memory dict)
  ├── Stores { value, expiry_timestamp } per key
  ├── get() checks expiry, returns None if expired
  └── Same interface as Redis (get/set/delete)
```

---

## 5. Frontend Deep-Dive

The frontend is a **React 18 Single-Page Application** built with TypeScript, styled with Tailwind CSS, and uses Recharts for data visualization.

### 5.1 Routing & Navigation

```
URL Structure:

  /login          → Login Page (public)
  /               → Dashboard (protected)
  /forecast       → Demand Forecasting (protected)
  /pricing        → Pricing Intelligence (protected)
  /sentiment      → Sentiment Analysis (protected)
  /copilot        → AI Copilot Chat (protected)
  /*              → Redirects to /
```

**Layout Structure:**
```
┌─────────────────────────────────────────────────────────────┐
│ ┌───────────┐  ┌──────────────────────────────────────────┐ │
│ │           │  │  Header (date, "Live" badge, user role)  │ │
│ │  Sidebar  │  ├──────────────────────────────────────────┤ │
│ │           │  │                                          │ │
│ │  Logo     │  │                                          │ │
│ │           │  │          Page Content                    │ │
│ │  Nav:     │  │          (<Outlet />)                    │ │
│ │  📊 Dash  │  │                                          │ │
│ │  📈 Fore  │  │                                          │ │
│ │  💰 Price │  │                                          │ │
│ │  💬 Senti │  │                                          │ │
│ │  🤖 Copil │  │                                          │ │
│ │           │  │                                          │ │
│ │  ───────  │  │                                          │ │
│ │  👤 User  │  │                                          │ │
│ │  Sign Out │  │                                          │ │
│ └───────────┘  └──────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

- Sidebar is **dark-themed** (`bg-gray-900`) with **orange accent** for active items
- **Mobile-responsive:** Hamburger menu on small screens with slide-out overlay
- Current date displayed in Indian locale (`en-IN`)
- "Live" green dot indicator in header

---

### 5.2 Authentication Flow

```
┌─────────────────────────────────────────────────────────────┐
│                    AUTHENTICATION FLOW                       │
│                                                             │
│  Page Load                                                  │
│    │                                                        │
│    ├── Check localStorage for token                         │
│    │   ├── Token exists → GET /auth/me                      │
│    │   │   ├── 200 OK → Set user, show protected route     │
│    │   │   └── 401    → Clear token, show login page       │
│    │   └── No token → Show login page (isLoading=false)    │
│    │                                                        │
│  Login Form Submit                                          │
│    │                                                        │
│    ├── POST /auth/login { email, password }                 │
│    │   ├── 200 → Store token + user in localStorage        │
│    │   │         Set React state → redirect to /            │
│    │   └── 401 → Show "Invalid credentials" error          │
│    │                                                        │
│  Any Protected API Call                                     │
│    │                                                        │
│    ├── Axios interceptor attaches Bearer token              │
│    │   ├── 200 → Process response normally                 │
│    │   └── 401 → Clear localStorage → redirect to /login   │
│    │             (skipped for /auth/login, /auth/register)  │
│    │                                                        │
│  Sign Out                                                   │
│    │                                                        │
│    └── Clear localStorage → Set state to null → /login      │
└─────────────────────────────────────────────────────────────┘
```

**Key implementation details:**
- `useRef` prevents duplicate `/auth/me` calls on React strict mode double-mount
- User data is persisted to `localStorage` for instant hydration on page reload
- 401 interceptor skips auth endpoints to prevent redirect loops during login

---

### 5.3 Dashboard Page

**File:** `frontend/src/components/Dashboard/DashboardPage.tsx`

```
┌─────────────────────────────────────────────────────────────┐
│  [Refresh ↻]                              [Export CSV ⬇]    │
│                                                             │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │
│  │Total Rev │ │  Orders  │ │ Products │ │Avg Rating│      │
│  │₹6.14 Cr  │ │  75,508  │ │    8     │ │   3.59   │      │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘      │
│                                                             │
│  ┌─────────────────────────────────────────────────┐       │
│  │  Revenue Trend (30 days)                        │       │
│  │  ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~ (Area Chart)      │       │
│  │  Orange gradient fill, ₹ tooltip                │       │
│  └─────────────────────────────────────────────────┘       │
│                                                             │
│  ┌────────────────────┐  ┌──────────────────────────┐      │
│  │ Top 5 Products     │  │ Regional Breakdown       │      │
│  │ ████████ Silk Saree│  │    🟠 Tamil Nadu         │      │
│  │ █████ Spice Box    │  │    🔵 Kerala             │      │
│  │ ████ Yoga Mat      │  │    🟢 Punjab             │      │
│  │ ███ Cotton Kurta   │  │    (Donut Pie Chart)     │      │
│  │ ██ Phone Case      │  │                          │      │
│  │ (Horizontal Bar)   │  │                          │      │
│  └────────────────────┘  └──────────────────────────┘      │
│                                                             │
│  ┌─────────────────────────────────────────────────┐       │
│  │ Recent Reviews                                   │       │
│  │ 🟢 "Very satisfied..." — Sneha Gupta ★★★★★      │       │
│  │ 🟡 "Product is okay..." — Anita Desai ★★★       │       │
│  │ 🔴 "Delivery was late..." — Deepika ★★          │       │
│  └─────────────────────────────────────────────────┘       │
└─────────────────────────────────────────────────────────────┘
```

**Features:**
- 4 stat cards with icons and Indian number formatting (`en-IN` locale)
- 30-day revenue trend as an AreaChart with orange gradient
- Top products as horizontal BarChart
- Regional breakdown as donut PieChart (6 colors)
- Recent reviews with sentiment-colored dots (green/yellow/red)
- Export CSV triggers a blob download of sales data

---

### 5.4 Forecast Page

**File:** `frontend/src/components/Forecast/ForecastPage.tsx`

```
┌─────────────────────────────────────────────────────────────┐
│  Product: [Cotton Kurta ▼]   Horizon: [30] [60] [90] days  │
│                                                [Run Forecast]│
│                                                             │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐                    │
│  │ Accuracy │ │  Model   │ │Predicted │                    │
│  │  88.0%   │ │Statistic.│ │ 1,234    │                    │
│  └──────────┘ └──────────┘ └──────────┘                    │
│                                                             │
│  ┌─────────────────────────────────────────────────┐       │
│  │  Demand Forecast                                 │       │
│  │  ┈┈┈┈┈┈┈┈┈┈┈┈ confidence band (light orange)   │       │
│  │  ─────────── prediction line (orange)            │       │
│  │  ┈┈┈┈┈┈┈┈┈┈┈┈ confidence band                  │       │
│  │  (Area Chart with upper/lower bounds)            │       │
│  └─────────────────────────────────────────────────┘       │
│                                                             │
│  ┌─────────────────────────────────────────────────┐       │
│  │ Predictions Table (first 15 rows)                │       │
│  │ Date        │ Predicted │ Lower  │ Upper         │       │
│  │ 2026-03-10  │    42     │   35   │   49          │       │
│  │ 2026-03-11  │    45     │   37   │   53          │       │
│  │ ...                                              │       │
│  └─────────────────────────────────────────────────┘       │
└─────────────────────────────────────────────────────────────┘
```

---

### 5.5 Pricing Page

**File:** `frontend/src/components/Pricing/PricingPage.tsx`

```
┌─────────────────────────────────────────────────────────────┐
│  Product: [Cotton Kurta ▼]          [Get Recommendation]    │
│                                                             │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │
│  │Your Price│ │ AI Recom │ │ROI Impact│ │Avg Compet│      │
│  │  ₹899    │ │  ₹845    │ │  +8.5%   │ │  ₹862    │      │
│  │          │ │ 🟢 green │ │          │ │          │      │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘      │
│                                                             │
│  ┌─────────────────────────────────────────────────┐       │
│  │  Competitor Prices (Bar Chart)                   │       │
│  │  RajTraders ████████  ₹912                       │       │
│  │  IndiaStore ███████   ₹856                       │       │
│  │  DesiDirect ████████  ₹878                       │       │
│  │  Your Price ████████  ₹899 (dashed)             │       │
│  │  AI Recom.  ███████   ₹845 (green dashed)      │       │
│  └─────────────────────────────────────────────────┘       │
│                                                             │
│  ┌─────────────────────────────────────────────────┐       │
│  │ 💡 AI Rationale                                  │       │
│  │ "Based on competitor analysis showing avg price  │       │
│  │  of ₹862 and your cost of ₹500..."             │       │
│  └─────────────────────────────────────────────────┘       │
│                                                             │
│  ┌─────────────────────────────────────────────────┐       │
│  │ What-If Simulator                                │       │
│  │ Proposed Price: [₹ 825        ] [Simulate]       │       │
│  │                                                   │       │
│  │ Daily Revenue: ₹12,400 → ₹13,100 (+5.6%)       │       │
│  │ Margin:        44.4% → 39.4% (-5.0%)            │       │
│  │ Profit Impact: +2.3%                             │       │
│  └─────────────────────────────────────────────────┘       │
└─────────────────────────────────────────────────────────────┘
```

---

### 5.6 Sentiment Page

**File:** `frontend/src/components/Sentiment/SentimentPage.tsx`

```
┌─────────────────────────────────────────────────────────────┐
│  [Overview]  [Reviews]  [Issues]     ← 3 tabs              │
│                                                             │
│  TAB: Overview                                              │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │
│  │Total Rev │ │Avg Rating│ │Positive% │ │Negative% │      │
│  │   480    │ │  3.59    │ │  55.2%   │ │  29.8%   │      │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘      │
│                                                             │
│  ┌───────────────────┐  ┌───────────────────────────┐      │
│  │ Sentiment Split   │  │ Aspect Scores             │      │
│  │   🟢 55% Positive │  │ Quality  █████████ 0.72   │      │
│  │   🟡 15% Neutral  │  │ Delivery ███████   0.58   │      │
│  │   🔴 30% Negative │  │ Packaging████████  0.65   │      │
│  │   (Pie Chart)     │  │ (Bar Chart)               │      │
│  └───────────────────┘  └───────────────────────────┘      │
│                                                             │
│  Trending Issues: [Late Delivery] [Quality Complaints] ... │
│                                                             │
│  TAB: Reviews                                               │
│  Product: [Cotton Kurta ▼]                                  │
│  ┌─────────────────────────────────────────────────┐       │
│  │ ★★★★★ "Excellent quality!" 🟢 POSITIVE [EN]    │       │
│  │ ★★☆☆☆ "खराब क्वालिटी" 🔴 NEGATIVE [HI]        │       │
│  │ ...                                              │       │
│  └─────────────────────────────────────────────────┘       │
│                                                             │
│  TAB: Issues                                                │
│  Product: [Cotton Kurta ▼]                                  │
│  ┌──────────────────┐ ┌──────────────────┐                 │
│  │ Delivery Issues  │ │ Quality Issues   │                 │
│  │ 15 complaints    │ │ 8 complaints     │                 │
│  │ "Late delivery"  │ │ "Material poor"  │                 │
│  │ "Took 15 days"   │ │ "Color faded"    │                 │
│  └──────────────────┘ └──────────────────┘                 │
└─────────────────────────────────────────────────────────────┘
```

---

### 5.7 Copilot Chat Page

**File:** `frontend/src/components/Copilot/CopilotPage.tsx`

```
┌─────────────────────────────────────────────────────────────┐
│  🤖 AI Business Copilot                                     │
│                                                             │
│  (Empty State — 6 suggestion buttons)                       │
│  [Show my sales overview]  [Demand forecast]                │
│  [Why are sales dropping in Maharashtra?]                   │
│  [मेरा Maharashtra में sales क्यों गिर रहा है?]               │
│  [Recommend pricing]  [Show review sentiment]               │
│                                                             │
│  ┌─────────────────────────────────────────────────┐       │
│  │              Chat Messages                       │       │
│  │                                                   │       │
│  │  You: Show my sales overview              [blue] │       │
│  │                                                   │       │
│  │  🤖 📊 Sales Performance Overview         [gray] │       │
│  │     Here's your business summary:                │       │
│  │     • Total Revenue: ₹6.14 Cr                    │       │
│  │     • Total Orders: 75,508                       │       │
│  │     • Trend: ↗ Upward                            │       │
│  │                                                   │       │
│  │     Intent: SALES_TREND                          │       │
│  │                                                   │       │
│  │     📋 Recommendations:                          │       │
│  │     • Focus on top-performing products           │       │
│  │     • Monitor daily trends                       │       │
│  │     • Consider regional promotions               │       │
│  │                                                   │       │
│  └─────────────────────────────────────────────────┘       │
│                                                             │
│  ┌─────────────────────────────────────────────┐ [Send]    │
│  │ Ask anything about your business...          │           │
│  │ अपने बिज़नेस के बारे में कुछ भी पूछें...       │           │
│  └─────────────────────────────────────────────┘           │
└─────────────────────────────────────────────────────────────┘
```

**Features:**
- Click-to-send suggestion buttons (English + Hindi)
- User messages aligned right in blue bubbles
- Bot messages aligned left with orange robot avatar
- Intent badge shown on bot responses
- Recommendations rendered as bulleted list
- Loading state: "Analyzing your data..." with spinner

---

## 6. API Reference

### Complete Endpoint List

| # | Method | Path | Auth | Description | Response Type |
|---|---|---|---|---|---|
| 1 | `GET` | `/` | No | App info | `{ app, version, status, docs }` |
| 2 | `GET` | `/health` | No | Health check | `{ status: "healthy" }` |
| 3 | `POST` | `/auth/login` | No | Login | `TokenResponse` |
| 4 | `POST` | `/auth/register` | No | Register user | `UserResponse` |
| 5 | `GET` | `/auth/me` | Yes | Current user | `UserResponse` |
| 6 | `GET` | `/forecast/{product_id}` | Yes | Demand forecast | `ForecastResponse` |
| 7 | `GET` | `/pricing/{pid}/recommendations` | Yes | Pricing AI | `PricingRecommendation` |
| 8 | `POST` | `/pricing/{pid}/simulator` | Yes | What-if simulator | `SimulatorResponse` |
| 9 | `GET` | `/sentiment/summary/{seller_id}` | Yes | Sentiment stats | `SentimentSummary` |
| 10 | `GET` | `/sentiment/issues/{product_id}` | Yes | Issue clusters | `list[IssueCluster]` |
| 11 | `GET` | `/sentiment/reviews/{product_id}` | Yes | Product reviews | `list[ReviewItem]` |
| 12 | `POST` | `/copilot/chat` | Yes | AI chat | `CopilotResponse` |
| 13 | `GET` | `/analytics/dashboard` | Yes | Dashboard data | `DashboardResponse` |
| 14 | `GET` | `/analytics/products` | Yes | Product list | `list[Product]` |
| 15 | `GET` | `/analytics/reports/export` | Yes | Export report | CSV stream / JSON |
| 16 | `POST` | `/datasync/trigger` | Yes | Trigger sync | `SyncStatus` |
| 17 | `GET` | `/datasync/status` | Yes | Sync status | `list[SyncStatus]` |

### Interactive API Documentation

When the backend is running, visit:
- **Swagger UI:** [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc:** [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## 7. Data Flow Diagrams

### 7.1 End-to-End Login → Dashboard Flow

```
User opens http://localhost:5174
  │
  ├── AuthProvider checks localStorage for token
  │   └── No token → renders /login (PublicRoute)
  │
  ├── User submits email + password
  │   └── POST /auth/login → 200 { access_token, user }
  │       └── Store in localStorage + React state
  │           └── Navigate to / (ProtectedRoute)
  │
  ├── DashboardPage mounts → useEffect
  │   └── GET /analytics/dashboard (with Bearer token)
  │       └── Backend:
  │           ├── Decode JWT → get user_id
  │           ├── Query products WHERE seller_id = user_id
  │           ├── Aggregate: revenue, orders, ratings
  │           ├── Revenue trend: GROUP BY date (last 30 days)
  │           ├── Top products: GROUP BY product (top 5)
  │           ├── Regional: GROUP BY region
  │           └── Recent reviews: ORDER BY date DESC LIMIT 5
  │       └── 200 { total_revenue, revenue_trend, ... }
  │
  └── React renders: stat cards, charts, review list
```

### 7.2 Forecasting Flow

```
User selects product + horizon → clicks "Run Forecast"
  │
  ├── GET /forecast/3?horizon=30
  │   └── Backend:
  │       ├── Check cache: "forecast:3:30"
  │       │   ├── HIT → return cached result
  │       │   └── MISS ↓
  │       ├── Fetch 365-day sales history for product #3
  │       ├── Run forecasting algorithm:
  │       │   ├── If Prophet installed → Prophet model
  │       │   ├── Else if ≥14 points → Statistical ensemble
  │       │   │   ├── Linear trend (polyfit)
  │       │   │   ├── Weekly seasonality factors
  │       │   │   └── 95% confidence intervals
  │       │   └── Else → Simple moving average
  │       ├── Store in cache (TTL = 6 hours)
  │       ├── Save to forecast_results table
  │       └── Return { predictions[], mape, model_used }
  │
  └── React renders: line chart with confidence band + table
```

### 7.3 Copilot Conversation Flow

```
User types: "Why are my sales dropping in Maharashtra?"
  │
  ├── POST /copilot/chat { message: "Why are my sales..." }
  │   └── Backend:
  │       ├── Classify intent → SALES_TREND
  │       │   (matched regex: "sales.*drop")
  │       ├── Extract entities:
  │       │   ├── region: "Maharashtra"
  │       │   ├── time_period: 30 (default)
  │       │   └── language: "en"
  │       ├── Gather data:
  │       │   ├── Sales by date (last 30 days)
  │       │   ├── Filter by region if specified
  │       │   ├── Compare: last 7 days vs. previous 7
  │       │   └── Count negative reviews
  │       ├── Generate response:
  │       │   ├── Format in English (detected language)
  │       │   ├── Include revenue + order totals
  │       │   ├── Include trend direction
  │       │   └── Add recommendations list
  │       └── Return { reply, intent, charts, recommendations }
  │
  └── React renders: bot message bubble with intent badge
```

---

## 8. Seed Data & Demo

**File:** `backend/scripts/seed_data.py`

The seed script populates the database with realistic Indian e-commerce data for demonstration.

### What Gets Created

| Entity | Count | Details |
|---|---|---|
| **Users** | 3 | Admin (Karthika Prakash), Manager (Rahul Sharma), Viewer (Priya Patel) |
| **Products** | 8 | Indian goods across diverse categories |
| **Sales Data** | ~2,920 | 365 days × 8 products with realistic patterns |
| **Reviews** | ~480 | 55% positive, 15% neutral, 30% negative (Hindi + English) |
| **Competitor Prices** | ~24 | 6 named Indian competitors |
| **Marketplace Connections** | 3 | Amazon, Flipkart, Meesho |

### Product Catalog

| # | Product | Category | Price (₹) | Cost (₹) | MRP (₹) | Marketplace |
|---|---|---|---|---|---|---|
| 1 | Cotton Kurta - Premium | Fashion | 899 | 350 | 1299 | Amazon |
| 2 | Silk Saree - Banarasi | Fashion | 2499 | 1200 | 3999 | Flipkart |
| 3 | Spice Box - Masala Dabba | Kitchen | 699 | 280 | 999 | Amazon |
| 4 | Phone Case - Printed Mandala | Electronics | 299 | 80 | 499 | Meesho |
| 5 | Jhumka Earrings - Traditional | Jewelry | 449 | 150 | 699 | Flipkart |
| 6 | Jute Bag - Eco-Friendly | Bags | 399 | 120 | 599 | Amazon |
| 7 | Assam Tea - Premium CTC | Food | 349 | 140 | 499 | Amazon |
| 8 | Yoga Mat - Anti-Slip Premium | Fitness | 799 | 300 | 1199 | Flipkart |

### Indian Festival Multipliers

Sales data includes realistic seasonal spikes aligned with Indian festivals:

| Month | Festival/Event | Sales Multiplier |
|---|---|---|
| January | Republic Day Sale | 1.4× |
| March | Holi | 1.3× |
| August | Independence Day | 1.5× |
| September | Navratri | 1.6× |
| October | Dussehra | 1.7× |
| November | Diwali (biggest event) | **2.0×** |
| December | Christmas / Year-End | 1.5× |

### Demo Credentials

| Role | Email | Password |
|---|---|---|
| Admin | `seller@example.com` | `password123` |
| Manager | `manager@example.com` | `password123` |
| Viewer | `viewer@example.com` | `password123` |

---

## 9. Indian Context & Localization

SellerSense AI is built with deep Indian market context:

### Bilingual Support (Hindi + English)

- **Sentiment Analysis:** Keyword dictionaries in both Hindi (Devanagari) and English
  - Hindi positive: अच्छा, शानदार, बढ़िया, खुश, संतुष्ट
  - Hindi negative: खराब, बेकार, टूटा, घटिया, निराश
- **AI Copilot:** Detects Hindi input via Unicode range (U+0900–U+097F), responds in same language
- **Reviews:** Mix of Hindi and English reviews with language tags
- **Chat suggestions:** Both Hindi and English quick-reply buttons

### Indian Marketplace Integration

- **Amazon India** (amazon.in)
- **Flipkart** (India's largest local marketplace)
- **Meesho** (Social commerce platform popular with MSMEs)

### Regional Analysis

Sales data spans **14 Indian states**:
Tamil Nadu, Kerala, Punjab, Madhya Pradesh, Karnataka, Haryana, Bihar, Gujarat, Uttar Pradesh, Telangana, Maharashtra, Rajasthan, Delhi, West Bengal

### Currency & Number Formatting

- All prices in Indian Rupees (₹)
- Numbers formatted in Indian locale (`en-IN`): ₹61,44,068 (lakhs/crores notation)

### Indian Competitor Names

Mock competitors use Indian-themed names:
RajTraders, IndiaStore24, DesiDirect, ValueBazaar, ShopIndia, MegaDeal

---

## 10. Running the Prototype

### Prerequisites

- **Python** 3.11+ (3.14 supported)
- **Node.js** 18+ with npm
- No Docker required for development (SQLite + in-memory cache)

### Quick Start

```bash
# 1. Clone and setup backend
cd sellersense-ai/backend
pip install -r requirements.txt

# 2. Seed the database with demo data
python scripts/seed_data.py

# 3. Start the backend (auto-reload enabled)
uvicorn app.main:app --reload --port 8000

# 4. In a new terminal — setup and start frontend
cd sellersense-ai/frontend
npm install
npm run dev

# 5. Open in browser
# → http://localhost:5173 (or 5174 if 5173 is busy)
# → Login with: seller@example.com / password123
```

### Verify It's Working

```bash
# Test backend health
curl http://localhost:8000/health

# Test login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"seller@example.com","password":"password123"}'

# Test dashboard (use token from login response)
curl http://localhost:8000/analytics/dashboard \
  -H "Authorization: Bearer <your_token>"
```

### API Documentation

Visit [http://localhost:8000/docs](http://localhost:8000/docs) for interactive Swagger UI.

---

## 11. Production Roadmap

### What the Prototype Demonstrates

| Feature | Prototype Implementation | Production Upgrade |
|---|---|---|
| **Forecasting** | Statistical ensemble (trend + seasonality) | Prophet + XGBoost + LSTM ensemble on SageMaker |
| **Sentiment** | Rule-based keyword matching | Fine-tuned BERT/IndicBERT on SageMaker |
| **Copilot** | Regex intent + template responses | Amazon Bedrock (Claude 3) with RAG |
| **Pricing** | Weighted cost/market formula | Reinforcement learning price optimizer |
| **Database** | SQLite (local file) | AWS RDS PostgreSQL |
| **Cache** | In-memory dict | AWS ElastiCache (Redis) |
| **Data Sync** | Mock endpoints | Real Amazon SP-API, Flipkart, Meesho APIs |
| **Auth** | JWT (single-factor) | JWT + 2FA + OAuth marketplace login |
| **Hosting** | Local dev server | AWS Lambda + API Gateway + CloudFront |

### AWS Architecture (Production)

```
CloudFront CDN → S3 (React build)
                      │
                API Gateway
                      │
              AWS Lambda (FastAPI)
                      │
         ┌────────────┼────────────┐
         │            │            │
    RDS PostgreSQL  ElastiCache  S3 Exports
         │            (Redis)
         │
    ┌────┴─────────────────┐
    │                      │
SageMaker Endpoints   Amazon Bedrock
 (Prophet/XGBoost/     (Claude 3 Sonnet
  LSTM/BERT)            for Copilot)
```

---

## File Structure

```
sellersense-ai/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              ← FastAPI app entry point
│   │   ├── config.py            ← Settings (Pydantic)
│   │   ├── database.py          ← SQLAlchemy engine + sessions
│   │   ├── cache.py             ← Redis / in-memory cache
│   │   ├── models/
│   │   │   └── __init__.py      ← 8 SQLAlchemy models
│   │   ├── schemas.py           ← Pydantic request/response schemas
│   │   ├── services/
│   │   │   └── auth.py          ← JWT + bcrypt auth logic
│   │   └── api/
│   │       ├── auth.py          ← /auth/* endpoints
│   │       ├── forecast.py      ← /forecast/* endpoints
│   │       ├── pricing.py       ← /pricing/* endpoints
│   │       ├── sentiment.py     ← /sentiment/* endpoints
│   │       ├── copilot.py       ← /copilot/* endpoints
│   │       ├── analytics.py     ← /analytics/* endpoints
│   │       └── datasync.py      ← /datasync/* endpoints
│   ├── scripts/
│   │   └── seed_data.py         ← Database seeding script
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── main.tsx             ← React entry point
│   │   ├── App.tsx              ← Router + auth wrapper
│   │   ├── index.css            ← Tailwind + custom styles
│   │   ├── types/
│   │   │   └── index.ts         ← TypeScript interfaces
│   │   ├── services/
│   │   │   └── api.ts           ← Axios client + all API calls
│   │   ├── hooks/
│   │   │   └── useAuth.tsx      ← Auth context + JWT management
│   │   ├── pages/
│   │   │   └── LoginPage.tsx    ← Login form
│   │   └── components/
│   │       ├── Layout/
│   │       │   └── Layout.tsx   ← Sidebar + header shell
│   │       ├── Dashboard/
│   │       │   └── DashboardPage.tsx
│   │       ├── Forecast/
│   │       │   └── ForecastPage.tsx
│   │       ├── Pricing/
│   │       │   └── PricingPage.tsx
│   │       ├── Sentiment/
│   │       │   └── SentimentPage.tsx
│   │       └── Copilot/
│   │           └── CopilotPage.tsx
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.ts
│   └── tsconfig.json
├── docker-compose.yml           ← PostgreSQL + Redis (production)
├── README.md                    ← Quick start guide
└── HOW_IT_WORKS.md              ← This file
```

---

*Built with ❤️ by Team DEKADIA for the AI for Bharat Hackathon — Powered by AWS*
