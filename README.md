# SellerSense AI — Prototype

**AI-powered copilot for Indian MSME sellers on marketplaces like Amazon, Flipkart, and Meesho.**

## Quick Start

```bash
# 1. Start services with Docker Compose
docker-compose up -d

# 2. Run backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# 3. Seed mock data
python scripts/seed_data.py

# 4. Run frontend
cd ../frontend
npm install
npm run dev
```

- **App:** http://localhost:5173
- **API Docs:** http://localhost:8000/docs

## Default Login
- Email: `seller@example.com`
- Password: `password123`

## Tech Stack
- **Frontend:** React.js, TypeScript, Tailwind CSS, Recharts
- **Backend:** Python, FastAPI, PostgreSQL, Redis
- **ML/AI:** Prophet, scikit-learn (XGBoost), sentiment analysis
- **Cloud:** AWS-ready (SageMaker, Bedrock, S3)

*Team DEKADIA | AI for Bharat Hackathon | Powered by AWS*
