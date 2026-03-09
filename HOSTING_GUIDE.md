# SellerSense AI — Hosting & Deployment Guide

**Team:** DEKADIA | **Leader:** Karthika Prakash  
**Hackathon:** AI for Bharat — Powered by AWS

A step-by-step guide to deploy SellerSense AI from local development all the way to production on AWS.

---

## Table of Contents

1. [Deployment Options Overview](#1-deployment-options-overview)
2. [Option A — Local Machine (Development)](#2-option-a--local-machine-development)
3. [Option B — Docker Compose (Staging)](#3-option-b--docker-compose-staging)
4. [Option C — Single VPS / EC2 (Simple Production)](#4-option-c--single-vps--ec2-simple-production)
5. [Option D — Full AWS Cloud (Enterprise Production)](#5-option-d--full-aws-cloud-enterprise-production)
6. [Option E — Vercel + Railway (Quick & Free)](#6-option-e--vercel--railway-quick--free)
7. [Environment Variables Reference](#7-environment-variables-reference)
8. [Database Migration Guide](#8-database-migration-guide)
9. [SSL / HTTPS Setup](#9-ssl--https-setup)
10. [Domain & DNS Configuration](#10-domain--dns-configuration)
11. [Monitoring & Logging](#11-monitoring--logging)
12. [CI/CD Pipeline](#12-cicd-pipeline)
13. [Security Hardening Checklist](#13-security-hardening-checklist)
14. [Cost Estimation](#14-cost-estimation)
15. [Troubleshooting](#15-troubleshooting)

---

## 1. Deployment Options Overview

| Option | Best For | Cost | Complexity | Scale |
|---|---|---|---|---|
| **A. Local Machine** | Development & testing | Free | Low | Single user |
| **B. Docker Compose** | Team staging / demo | Free | Medium | Small team |
| **C. Single VPS / EC2** | Simple production | ₹500–2000/mo | Medium | 100s of users |
| **D. Full AWS Cloud** | Enterprise production | ₹5000–50000/mo | High | 10,000s of users |
| **E. Vercel + Railway** | Quick demo / hackathon | Free tier available | Low | 100s of users |

---

## 2. Option A — Local Machine (Development)

> **Use when:** You're developing, debugging, or giving a demo on your own machine.

### Prerequisites

| Software | Minimum Version | Check Command |
|---|---|---|
| Python | 3.11+ | `python --version` |
| Node.js | 18+ | `node --version` |
| npm | 9+ | `npm --version` |
| Git | 2.x | `git --version` |

### Step-by-Step

```bash
# 1. Clone the repository
git clone https://github.com/your-org/sellersense-ai.git
cd sellersense-ai

# 2. Backend setup
cd backend
python -m venv venv

# Activate virtual environment
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# 3. Seed the database (SQLite — no setup needed)
python scripts/seed_data.py

# 4. Start the backend
uvicorn app.main:app --reload --port 8000

# 5. In a NEW terminal — Frontend setup
cd sellersense-ai/frontend
npm install

# 6. Start the frontend
npm run dev

# 7. Open browser → http://localhost:5173
# Login: seller@example.com / password123
```

### What's Running

| Service | URL | Database |
|---|---|---|
| Backend API | http://localhost:8000 | SQLite (`backend/sellersense.db`) |
| Swagger Docs | http://localhost:8000/docs | — |
| Frontend | http://localhost:5173 | — |
| Cache | In-memory (dict) | — |

> **Note:** SQLite + in-memory cache are used automatically when Docker/PostgreSQL/Redis are not available. No additional configuration needed.

---

## 3. Option B — Docker Compose (Staging)

> **Use when:** You want PostgreSQL + Redis running locally, or sharing a staging environment with your team.

### Prerequisites

| Software | Minimum Version | Check Command |
|---|---|---|
| Docker | 24+ | `docker --version` |
| Docker Compose | 2.x | `docker compose version` |
| Node.js | 18+ | `node --version` |

### Step-by-Step

```bash
# 1. Clone the repository
git clone https://github.com/your-org/sellersense-ai.git
cd sellersense-ai

# 2. Create environment file
cp env.example .env
```

Edit `.env` — make sure these are set:
```env
DATABASE_URL=postgresql://sellersense:sellersense123@localhost:5432/sellersense
REDIS_URL=redis://localhost:6379
JWT_SECRET_KEY=your-very-long-random-secret-key-here-min-32-chars
FRONTEND_URL=http://localhost:5173
```

```bash
# 3. Start PostgreSQL + Redis
docker compose up -d

# Verify they're running:
docker compose ps
# Should show: sellersense-db (healthy), sellersense-redis (healthy)

# 4. Backend setup
cd backend
python -m venv venv
source venv/bin/activate     # or .\venv\Scripts\Activate.ps1 on Windows
pip install -r requirements.txt

# 5. Install PostgreSQL driver
pip install psycopg2-binary

# 6. Copy .env to backend directory
cp ../.env .env

# 7. Seed the database
python scripts/seed_data.py

# 8. Start backend
uvicorn app.main:app --reload --port 8000

# 9. In a NEW terminal — Frontend
cd sellersense-ai/frontend
npm install
npm run dev

# 10. Open browser → http://localhost:5173
```

### Architecture

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Frontend   │────→│   Backend    │────→│  PostgreSQL   │
│  Vite :5173  │     │ FastAPI :8000│     │  Docker :5432 │
└──────────────┘     └──────┬───────┘     └──────────────┘
                            │
                            └────────────→┌──────────────┐
                                          │    Redis     │
                                          │ Docker :6379 │
                                          └──────────────┘
```

### Stopping Services

```bash
# Stop PostgreSQL + Redis containers
docker compose down

# Stop AND delete all data
docker compose down -v
```

---

## 4. Option C — Single VPS / EC2 (Simple Production)

> **Use when:** You want a real production deployment accessible over the internet on a single server.

### Recommended Server Specs

| Resource | Minimum | Recommended |
|---|---|---|
| CPU | 2 vCPUs | 4 vCPUs |
| RAM | 4 GB | 8 GB |
| Disk | 20 GB SSD | 50 GB SSD |
| OS | Ubuntu 22.04 LTS | Ubuntu 22.04 LTS |

**AWS EC2:** `t3.medium` (4 GB RAM) or `t3.large` (8 GB RAM)  
**DigitalOcean:** Droplet $24/mo (4 GB) or $48/mo (8 GB)  
**Azure:** `B2s` or `B2ms`

### Step 1 — Server Setup

```bash
# SSH into your server
ssh ubuntu@your-server-ip

# Update system
sudo apt update && sudo apt upgrade -y

# Install essentials
sudo apt install -y git curl wget build-essential software-properties-common

# Install Python 3.11
sudo add-apt-repository ppa:deadsnakes/ppa -y
sudo apt install -y python3.11 python3.11-venv python3.11-dev

# Install Node.js 20 LTS
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install -y nodejs

# Install Docker
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER
# Log out and back in for group change to take effect

# Install Nginx (reverse proxy)
sudo apt install -y nginx

# Install Certbot (SSL)
sudo apt install -y certbot python3-certbot-nginx
```

### Step 2 — Deploy Application

```bash
# Clone repository
cd /opt
sudo mkdir sellersense-ai
sudo chown $USER:$USER sellersense-ai
git clone https://github.com/your-org/sellersense-ai.git /opt/sellersense-ai
cd /opt/sellersense-ai

# Start PostgreSQL + Redis
docker compose up -d

# Backend setup
cd backend
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install psycopg2-binary gunicorn

# Create production .env
cat > .env << 'EOF'
DATABASE_URL=postgresql://sellersense:sellersense123@localhost:5432/sellersense
REDIS_URL=redis://localhost:6379
JWT_SECRET_KEY=GENERATE_A_STRONG_64_CHAR_RANDOM_STRING_HERE
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
FRONTEND_URL=https://yourdomain.com
AWS_REGION=ap-south-1
EOF

# Generate a secure JWT secret (copy the output into .env)
python3.11 -c "import secrets; print(secrets.token_urlsafe(64))"

# Seed database
python scripts/seed_data.py

# Test that backend starts
uvicorn app.main:app --host 0.0.0.0 --port 8000
# Ctrl+C to stop after confirming it works
```

### Step 3 — Build Frontend

```bash
cd /opt/sellersense-ai/frontend
npm install

# Create production environment
cat > .env.production << 'EOF'
VITE_API_BASE_URL=https://yourdomain.com/api
EOF
```

You'll need to update `frontend/src/services/api.ts` for production. Change:
```typescript
const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
```

Then build:
```bash
npm run build
# Output: frontend/dist/ (static files)
```

### Step 4 — Setup Systemd Service (Backend)

Create a systemd service so the backend starts automatically and restarts on failure:

```bash
sudo tee /etc/systemd/system/sellersense-backend.service << 'EOF'
[Unit]
Description=SellerSense AI Backend
After=network.target docker.service
Requires=docker.service

[Service]
Type=simple
User=ubuntu
Group=ubuntu
WorkingDirectory=/opt/sellersense-ai/backend
Environment=PATH=/opt/sellersense-ai/backend/venv/bin:/usr/bin
ExecStart=/opt/sellersense-ai/backend/venv/bin/gunicorn app.main:app \
    --worker-class uvicorn.workers.UvicornWorker \
    --workers 4 \
    --bind 127.0.0.1:8000 \
    --timeout 120 \
    --access-logfile /var/log/sellersense/access.log \
    --error-logfile /var/log/sellersense/error.log
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

# Create log directory
sudo mkdir -p /var/log/sellersense
sudo chown ubuntu:ubuntu /var/log/sellersense

# Enable and start
sudo systemctl daemon-reload
sudo systemctl enable sellersense-backend
sudo systemctl start sellersense-backend

# Check status
sudo systemctl status sellersense-backend
```

### Step 5 — Configure Nginx Reverse Proxy

```bash
sudo tee /etc/nginx/sites-available/sellersense << 'EOF'
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    # Frontend (static files)
    root /opt/sellersense-ai/frontend/dist;
    index index.html;

    # Handle React Router (SPA)
    location / {
        try_files $uri $uri/ /index.html;
    }

    # Backend API proxy
    location /api/ {
        proxy_pass http://127.0.0.1:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 120s;
        proxy_connect_timeout 10s;
    }

    # Backend docs (optional — remove in production)
    location /docs {
        proxy_pass http://127.0.0.1:8000/docs;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /redoc {
        proxy_pass http://127.0.0.1:8000/redoc;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;

    # Gzip compression
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml;
    gzip_min_length 256;

    # Cache static assets
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2)$ {
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}
EOF

# Enable the site
sudo ln -sf /etc/nginx/sites-available/sellersense /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default

# Test nginx config
sudo nginx -t

# Reload nginx
sudo systemctl reload nginx
```

### Step 6 — SSL Certificate (HTTPS)

```bash
# Get free SSL certificate from Let's Encrypt
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Certbot will automatically:
# 1. Obtain the certificate
# 2. Modify nginx config to redirect HTTP → HTTPS
# 3. Set up auto-renewal

# Verify auto-renewal
sudo certbot renew --dry-run
```

### Step 7 — Verify Deployment

```bash
# Check all services
sudo systemctl status sellersense-backend   # Should be "active (running)"
docker compose ps                           # PostgreSQL + Redis "healthy"
sudo systemctl status nginx                 # Should be "active (running)"

# Test endpoints
curl https://yourdomain.com/api/health
# → {"status":"healthy"}

curl https://yourdomain.com
# → Should return the React app HTML
```

### Final Architecture

```
Internet
  │
  ▼
┌──────────────────────────────────────────────────┐
│  Nginx (:80/:443)                                │
│  ├── / → serves frontend/dist/ (React static)   │
│  └── /api/* → proxy to backend :8000             │
├──────────────────────────────────────────────────┤
│  Gunicorn + Uvicorn Workers (:8000)              │
│  └── FastAPI application (4 workers)             │
├──────────────────────────────────────────────────┤
│  Docker Containers                               │
│  ├── PostgreSQL (:5432)                          │
│  └── Redis (:6379)                               │
├──────────────────────────────────────────────────┤
│  Ubuntu 22.04 LTS                                │
│  EC2 t3.medium / DigitalOcean Droplet            │
└──────────────────────────────────────────────────┘
```

---

## 5. Option D — Full AWS Cloud (Enterprise Production)

> **Use when:** You need scalability, high availability, managed services, and SageMaker/Bedrock integration.

### AWS Services Used

| Service | Purpose | Estimated Cost |
|---|---|---|
| **EC2** or **ECS Fargate** | Run backend containers | $30–100/mo |
| **RDS PostgreSQL** | Managed database (Multi-AZ) | $30–80/mo |
| **ElastiCache Redis** | Managed cache | $15–50/mo |
| **S3** | Frontend hosting + data exports | $1–5/mo |
| **CloudFront** | CDN for frontend | $1–10/mo |
| **ALB** | Application Load Balancer | $20–40/mo |
| **Route 53** | DNS management | $0.50/mo |
| **ACM** | Free SSL certificates | Free |
| **SageMaker** | ML model hosting (optional) | $50–500/mo |
| **Bedrock** | AI copilot LLM (optional) | Pay per token |
| **CloudWatch** | Monitoring & logging | $5–20/mo |

### Step 1 — VPC & Networking

```bash
# Using AWS CLI — Create VPC with public + private subnets

aws ec2 create-vpc --cidr-block 10.0.0.0/16 --tag-specifications \
    'ResourceType=vpc,Tags=[{Key=Name,Value=sellersense-vpc}]'

# Create subnets (2 AZs for high availability)
# Public subnets:  10.0.1.0/24 (ap-south-1a), 10.0.2.0/24 (ap-south-1b)
# Private subnets: 10.0.3.0/24 (ap-south-1a), 10.0.4.0/24 (ap-south-1b)

# Create Internet Gateway + NAT Gateway
# Create Route Tables (public → IGW, private → NAT)
```

**Or use the AWS Console:**
1. VPC → Create VPC → "VPC and more" → 2 AZs, 2 public + 2 private subnets

### Step 2 — RDS PostgreSQL

```bash
aws rds create-db-instance \
    --db-instance-identifier sellersense-db \
    --db-instance-class db.t3.micro \
    --engine postgres \
    --engine-version 15 \
    --master-username sellersense \
    --master-user-password "YOUR_STRONG_PASSWORD" \
    --allocated-storage 20 \
    --storage-type gp3 \
    --db-name sellersense \
    --vpc-security-group-ids sg-xxxxx \
    --db-subnet-group-name sellersense-db-subnet \
    --multi-az \
    --backup-retention-period 7 \
    --region ap-south-1
```

**Or via Console:**
1. RDS → Create database → PostgreSQL 15
2. Template: Free tier (dev) or Production
3. Instance: `db.t3.micro` ($15/mo) or `db.t3.small` ($30/mo)
4. Storage: 20 GB gp3
5. VPC: Place in private subnets
6. Enable automated backups (7 days)

### Step 3 — ElastiCache Redis

```bash
aws elasticache create-cache-cluster \
    --cache-cluster-id sellersense-redis \
    --cache-node-type cache.t3.micro \
    --engine redis \
    --engine-version 7.0 \
    --num-cache-nodes 1 \
    --cache-subnet-group-name sellersense-cache-subnet \
    --security-group-ids sg-xxxxx \
    --region ap-south-1
```

### Step 4 — Build & Push Docker Image (Backend)

```bash
# Install Docker + AWS CLI locally

# Create ECR repository
aws ecr create-repository --repository-name sellersense-backend --region ap-south-1

# Login to ECR
aws ecr get-login-password --region ap-south-1 | \
    docker login --username AWS --password-stdin YOUR_ACCOUNT_ID.dkr.ecr.ap-south-1.amazonaws.com

# Build and push
cd backend
docker build -t sellersense-backend .
docker tag sellersense-backend:latest \
    YOUR_ACCOUNT_ID.dkr.ecr.ap-south-1.amazonaws.com/sellersense-backend:latest
docker push YOUR_ACCOUNT_ID.dkr.ecr.ap-south-1.amazonaws.com/sellersense-backend:latest
```

### Step 5 — Deploy Backend on ECS Fargate

Create a task definition (`task-definition.json`):

```json
{
  "family": "sellersense-backend",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "executionRoleArn": "arn:aws:iam::YOUR_ACCOUNT:role/ecsTaskExecutionRole",
  "containerDefinitions": [
    {
      "name": "backend",
      "image": "YOUR_ACCOUNT.dkr.ecr.ap-south-1.amazonaws.com/sellersense-backend:latest",
      "portMappings": [
        { "containerPort": 8000, "protocol": "tcp" }
      ],
      "environment": [
        { "name": "DATABASE_URL", "value": "postgresql://sellersense:PASSWORD@RDS_ENDPOINT:5432/sellersense" },
        { "name": "REDIS_URL", "value": "redis://ELASTICACHE_ENDPOINT:6379" },
        { "name": "JWT_SECRET_KEY", "value": "YOUR_SECRET" },
        { "name": "FRONTEND_URL", "value": "https://yourdomain.com" }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/sellersense-backend",
          "awslogs-region": "ap-south-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

```bash
# Register task definition
aws ecs register-task-definition --cli-input-json file://task-definition.json

# Create ECS cluster
aws ecs create-cluster --cluster-name sellersense-cluster

# Create service with ALB
aws ecs create-service \
    --cluster sellersense-cluster \
    --service-name sellersense-backend \
    --task-definition sellersense-backend \
    --desired-count 2 \
    --launch-type FARGATE \
    --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx,subnet-yyy],securityGroups=[sg-xxx],assignPublicIp=ENABLED}" \
    --load-balancers "targetGroupArn=arn:aws:elasticloadbalancing:...,containerName=backend,containerPort=8000"
```

### Step 6 — Host Frontend on S3 + CloudFront

```bash
# Build frontend for production
cd frontend
npm install
npm run build

# Create S3 bucket
aws s3 mb s3://sellersense-frontend --region ap-south-1

# Enable static website hosting
aws s3 website s3://sellersense-frontend \
    --index-document index.html \
    --error-document index.html

# Upload build files
aws s3 sync dist/ s3://sellersense-frontend --delete

# Create CloudFront distribution
aws cloudfront create-distribution \
    --origin-domain-name sellersense-frontend.s3.ap-south-1.amazonaws.com \
    --default-root-object index.html
```

**CloudFront Configuration (Console):**
1. Origin: S3 bucket
2. Viewer Protocol: Redirect HTTP to HTTPS
3. Cache Policy: CachingOptimized
4. Custom Error Pages: 403/404 → `/index.html` (for React Router)
5. Alternate Domain Names: `yourdomain.com`, `www.yourdomain.com`
6. SSL Certificate: ACM certificate (free)

### Step 7 — Route 53 DNS

```bash
# Create hosted zone
aws route53 create-hosted-zone --name yourdomain.com --caller-reference $(date +%s)

# Add A record → CloudFront (for frontend)
# Add A record → ALB (for api.yourdomain.com)
```

### Final AWS Architecture

```
                    Route 53 (DNS)
                         │
           ┌─────────────┴──────────────┐
           ▼                             ▼
    CloudFront CDN                     ALB
    (yourdomain.com)          (api.yourdomain.com)
           │                             │
           ▼                             ▼
    S3 Bucket                    ECS Fargate (×2)
    (React build)               (FastAPI containers)
                                         │
                          ┌──────────────┼──────────────┐
                          ▼              ▼              ▼
                    RDS PostgreSQL  ElastiCache    SageMaker
                    (Multi-AZ)     (Redis)        (ML models)
                                                       │
                                                  Amazon Bedrock
                                                  (Copilot LLM)
```

---

## 6. Option E — Vercel + Railway (Quick & Free)

> **Use when:** Hackathon demo, quick sharing, or proof of concept. Free tiers available.

### Frontend → Vercel

```bash
# 1. Install Vercel CLI
npm install -g vercel

# 2. Go to frontend directory
cd sellersense-ai/frontend

# 3. Update api.ts to use environment variable
# In src/services/api.ts:
# const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

# 4. Deploy to Vercel
vercel

# Follow prompts:
# - Link to existing project? No
# - Project name: sellersense-ai
# - Framework: Vite
# - Build command: npm run build
# - Output directory: dist

# 5. Set environment variable on Vercel
vercel env add VITE_API_BASE_URL
# Enter: https://your-railway-backend-url.railway.app

# 6. Redeploy
vercel --prod
```

**Or via Vercel Dashboard:**
1. Go to [vercel.com](https://vercel.com) → New Project
2. Import your GitHub repository
3. Root directory: `frontend`
4. Framework: Vite
5. Environment Variables: `VITE_API_BASE_URL` = your backend URL
6. Deploy

### Backend → Railway

```bash
# 1. Install Railway CLI
npm install -g @railway/cli

# 2. Login
railway login

# 3. Create new project
cd sellersense-ai/backend
railway init

# 4. Add PostgreSQL
railway add --plugin postgresql

# 5. Add Redis
railway add --plugin redis

# 6. Set environment variables
railway variables set JWT_SECRET_KEY="your-64-char-random-string"
railway variables set FRONTEND_URL="https://your-vercel-url.vercel.app"
# DATABASE_URL and REDIS_URL are auto-set by Railway plugins

# 7. Deploy
railway up

# 8. Get your backend URL
railway domain
# → https://sellersense-backend-xxxx.railway.app
```

**Or via Railway Dashboard:**
1. Go to [railway.app](https://railway.app) → New Project
2. Deploy from GitHub repo → Select `backend` folder
3. Add PostgreSQL service (click "+ New" → Database → PostgreSQL)
4. Add Redis service (click "+ New" → Database → Redis)
5. Variables are auto-linked
6. Add custom variables: `JWT_SECRET_KEY`, `FRONTEND_URL`
7. Deploy

### Post-Deploy: Seed the Database

```bash
# Railway provides a shell
railway run python scripts/seed_data.py
```

### Update CORS on Backend

Make sure your backend's CORS allows the Vercel frontend URL. Add to `FRONTEND_URL` in your environment:
```
FRONTEND_URL=https://sellersense-ai.vercel.app
```

---

## 7. Environment Variables Reference

All configuration is done through environment variables. Create a `.env` file or set them in your hosting platform.

| Variable | Required | Default | Description |
|---|---|---|---|
| `DATABASE_URL` | Yes | `sqlite:///./sellersense.db` | PostgreSQL connection string |
| `REDIS_URL` | No | `redis://localhost:6379` | Redis connection (falls back to memory) |
| `JWT_SECRET_KEY` | **Yes (production)** | `sellersense-jwt-secret-...` | **Must change in production!** Min 32 chars |
| `JWT_ALGORITHM` | No | `HS256` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | No | `60` | Token expiry in minutes |
| `FRONTEND_URL` | Yes | `http://localhost:5173` | Frontend URL for CORS |
| `AWS_REGION` | No | `ap-south-1` | AWS region (Mumbai) |
| `AWS_ACCESS_KEY_ID` | No | — | For SageMaker/Bedrock/S3 |
| `AWS_SECRET_ACCESS_KEY` | No | — | For SageMaker/Bedrock/S3 |
| `S3_BUCKET_NAME` | No | `sellersense-data` | S3 bucket for exports |
| `SAGEMAKER_FORECAST_ENDPOINT` | No | — | SageMaker endpoint name |
| `BEDROCK_MODEL_ID` | No | `anthropic.claude-3-sonnet...` | Bedrock model for copilot |

### Generating a Secure JWT Secret

```bash
# Python
python -c "import secrets; print(secrets.token_urlsafe(64))"

# OpenSSL
openssl rand -base64 48

# Node.js
node -e "console.log(require('crypto').randomBytes(48).toString('base64url'))"
```

### Example Production `.env`

```env
DATABASE_URL=postgresql://sellersense:StrongPassword123!@db-host:5432/sellersense
REDIS_URL=redis://redis-host:6379
JWT_SECRET_KEY=aB3dEf6hIj9kLm2nOp5qRs8tUv1wXy4zA7bCd0eFg3hIjKlMnOpQrStUvWxYz
ACCESS_TOKEN_EXPIRE_MINUTES=120
FRONTEND_URL=https://app.sellersense.ai
AWS_REGION=ap-south-1
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
```

---

## 8. Database Migration Guide

### SQLite → PostgreSQL Migration

When moving from local development (SQLite) to production (PostgreSQL):

```bash
# 1. Install PostgreSQL driver
pip install psycopg2-binary

# 2. Update DATABASE_URL in .env
DATABASE_URL=postgresql://sellersense:password@localhost:5432/sellersense

# 3. The app auto-creates tables on startup (Base.metadata.create_all)
# Just start the backend — tables will be created

# 4. Re-seed the database
python scripts/seed_data.py
```

### Using Alembic for Schema Migrations (recommended for production)

```bash
# 1. Initialize Alembic (one-time setup)
cd backend
alembic init alembic

# 2. Edit alembic/env.py — set target_metadata
# from app.models import Base
# target_metadata = Base.metadata

# 3. Edit alembic.ini — set sqlalchemy.url
# sqlalchemy.url = postgresql://sellersense:password@localhost:5432/sellersense

# 4. Generate migration from current models
alembic revision --autogenerate -m "initial schema"

# 5. Apply migration
alembic upgrade head

# 6. For future schema changes:
# - Edit models in app/models/__init__.py
# - Generate: alembic revision --autogenerate -m "description"
# - Apply:    alembic upgrade head
```

---

## 9. SSL / HTTPS Setup

### Option A — Let's Encrypt (Free, VPS/EC2)

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Get certificate (nginx will be auto-configured)
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Auto-renewal is set up automatically
# Verify with:
sudo certbot renew --dry-run

# Certificates renew every 90 days automatically
```

### Option B — AWS ACM (Free, AWS services)

```bash
# Request certificate
aws acm request-certificate \
    --domain-name yourdomain.com \
    --subject-alternative-names "*.yourdomain.com" \
    --validation-method DNS \
    --region ap-south-1

# Add the DNS validation CNAME record to your domain
# Certificate is auto-renewed by AWS
```

Use this ACM certificate with CloudFront and ALB.

### Option C — Cloudflare (Free, any hosting)

1. Sign up at [cloudflare.com](https://cloudflare.com)
2. Add your domain
3. Change nameservers at your registrar to Cloudflare's
4. Enable "Full (strict)" SSL/TLS mode
5. Cloudflare provides free SSL + CDN + DDoS protection

---

## 10. Domain & DNS Configuration

### Buy a Domain

| Registrar | Price (`.com`) | Notes |
|---|---|---|
| [Namecheap](https://namecheap.com) | ~₹800/yr | Good for Indian registrations |
| [GoDaddy](https://godaddy.com) | ~₹900/yr | Popular in India |
| [Google Domains](https://domains.google) | ~₹1000/yr | Clean interface |
| [AWS Route 53](https://aws.amazon.com/route53/) | ~₹1000/yr | Best for AWS deployments |
| [Hostinger](https://hostinger.in) | ~₹700/yr | Budget-friendly |

### DNS Records

| Type | Name | Value | Purpose |
|---|---|---|---|
| A | `@` | `YOUR_SERVER_IP` | Root domain → server (VPS) |
| A | `www` | `YOUR_SERVER_IP` | www subdomain → server |
| CNAME | `@` | `xxx.cloudfront.net` | Root domain → CloudFront (AWS) |
| CNAME | `api` | `alb-xxx.ap-south-1.elb.amazonaws.com` | API subdomain → ALB |
| CNAME | `www` | `yourdomain.com` | www redirect |

---

## 11. Monitoring & Logging

### Application Logs

```bash
# Systemd logs (VPS deployment)
sudo journalctl -u sellersense-backend -f --no-pager

# View log files
tail -f /var/log/sellersense/access.log
tail -f /var/log/sellersense/error.log

# Nginx logs
tail -f /var/log/nginx/access.log
tail -f /var/log/nginx/error.log
```

### AWS CloudWatch (AWS deployment)

```bash
# ECS container logs are automatically sent to CloudWatch
# View at: CloudWatch → Log Groups → /ecs/sellersense-backend

# Create alarms
aws cloudwatch put-metric-alarm \
    --alarm-name "SellerSense-HighCPU" \
    --metric-name CPUUtilization \
    --namespace AWS/ECS \
    --statistic Average \
    --period 300 \
    --threshold 80 \
    --comparison-operator GreaterThanThreshold \
    --evaluation-periods 2
```

### Health Check Endpoint

The backend provides a built-in health check:

```bash
# Simple health check (use for load balancer / uptime monitoring)
curl https://yourdomain.com/api/health
# → {"status": "healthy"}

# Detailed check
curl https://yourdomain.com/api/
# → {"app": "SellerSense AI", "version": "1.0.0", "status": "running"}
```

### Uptime Monitoring (Free)

| Service | Free Tier | URL |
|---|---|---|
| [UptimeRobot](https://uptimerobot.com) | 50 monitors, 5-min intervals | uptimerobot.com |
| [Better Stack](https://betterstack.com) | 10 monitors | betterstack.com |
| [Pingdom](https://pingdom.com) | 1 monitor | pingdom.com |

Configure to check `https://yourdomain.com/api/health` every 5 minutes.

---

## 12. CI/CD Pipeline

### GitHub Actions (Recommended)

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy SellerSense AI

on:
  push:
    branches: [main]

env:
  AWS_REGION: ap-south-1

jobs:
  # ── Test ──
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Setup Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install backend dependencies
        run: |
          cd backend
          pip install -r requirements.txt
          pip install pytest httpx

      - name: Run backend tests
        run: |
          cd backend
          python -m pytest tests/ -v
        continue-on-error: true

      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: "20"

      - name: Build frontend
        run: |
          cd frontend
          npm ci
          npm run build

  # ── Deploy Backend (ECR + ECS) ──
  deploy-backend:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v4
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: ${{ env.AWS_REGION }}

      - name: Login to Amazon ECR
        id: ecr-login
        uses: aws-actions/amazon-ecr-login@v2

      - name: Build and push Docker image
        run: |
          cd backend
          docker build -t sellersense-backend .
          docker tag sellersense-backend:latest \
            ${{ steps.ecr-login.outputs.registry }}/sellersense-backend:latest
          docker push ${{ steps.ecr-login.outputs.registry }}/sellersense-backend:latest

      - name: Deploy to ECS
        run: |
          aws ecs update-service \
            --cluster sellersense-cluster \
            --service sellersense-backend \
            --force-new-deployment

  # ── Deploy Frontend (S3 + CloudFront) ──
  deploy-frontend:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: "20"

      - name: Build frontend
        run: |
          cd frontend
          npm ci
          npm run build
        env:
          VITE_API_BASE_URL: https://api.yourdomain.com

      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v4
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: ${{ env.AWS_REGION }}

      - name: Deploy to S3
        run: aws s3 sync frontend/dist/ s3://sellersense-frontend --delete

      - name: Invalidate CloudFront cache
        run: |
          aws cloudfront create-invalidation \
            --distribution-id ${{ secrets.CLOUDFRONT_DISTRIBUTION_ID }} \
            --paths "/*"
```

### GitHub Secrets to Configure

| Secret | Value |
|---|---|
| `AWS_ACCESS_KEY_ID` | IAM user access key |
| `AWS_SECRET_ACCESS_KEY` | IAM user secret key |
| `CLOUDFRONT_DISTRIBUTION_ID` | CloudFront distribution ID |

---

## 13. Security Hardening Checklist

### Before Going to Production

- [ ] **Change JWT secret** — Generate a 64+ character random string
- [ ] **Change database password** — Use a strong, unique password
- [ ] **Set `FRONTEND_URL`** — Restrict CORS to your actual domain only
- [ ] **Remove Swagger docs** — Set `docs_url=None, redoc_url=None` in production
- [ ] **Enable HTTPS** — All traffic must be encrypted
- [ ] **Set secure cookie flags** — `HttpOnly`, `Secure`, `SameSite`
- [ ] **Rate limiting** — Add `slowapi` or nginx rate limiting
- [ ] **Input validation** — Pydantic schemas already handle this
- [ ] **SQL injection** — SQLAlchemy ORM prevents this
- [ ] **CORS** — Only allow your frontend domain
- [ ] **Environment variables** — Never commit `.env` files to Git
- [ ] **Database backups** — Enable automated daily backups

### Nginx Rate Limiting

```nginx
# Add to nginx.conf http block:
limit_req_zone $binary_remote_addr zone=api:10m rate=30r/m;

# Add to server block:
location /api/ {
    limit_req zone=api burst=20 nodelay;
    proxy_pass http://127.0.0.1:8000/;
    ...
}
```

### Disable Swagger in Production

In `backend/app/main.py`, conditionally disable docs:

```python
import os

docs_url = "/docs" if os.getenv("ENVIRONMENT") != "production" else None
redoc_url = "/redoc" if os.getenv("ENVIRONMENT") != "production" else None

app = FastAPI(
    title="SellerSense AI",
    docs_url=docs_url,
    redoc_url=redoc_url,
)
```

### `.gitignore` (Important!)

```gitignore
# Never commit these
.env
*.db
sellersense.db
__pycache__/
venv/
node_modules/
dist/
.vscode/
*.pyc
```

---

## 14. Cost Estimation

### Monthly Costs by Deployment Option

#### Option A — Local Development
| Item | Cost |
|---|---|
| Everything | **₹0** |

#### Option C — Single VPS (EC2 t3.medium)
| Item | Cost (₹/mo) |
|---|---|
| EC2 t3.medium (Mumbai) | ₹2,500 |
| EBS 30GB gp3 | ₹200 |
| Domain (.com) | ₹70 |
| SSL (Let's Encrypt) | Free |
| **Total** | **~₹2,770/mo** |

#### Option D — Full AWS
| Item | Cost (₹/mo) |
|---|---|
| ECS Fargate (2 tasks, 0.5 vCPU, 1GB) | ₹2,500 |
| RDS db.t3.micro (PostgreSQL) | ₹1,300 |
| ElastiCache cache.t3.micro | ₹1,100 |
| ALB | ₹1,700 |
| S3 + CloudFront | ₹200 |
| Route 53 | ₹40 |
| CloudWatch | ₹400 |
| **Total (without ML)** | **~₹7,240/mo** |
| SageMaker (ml.t3.medium, on-demand) | +₹3,000 |
| Bedrock (Claude Sonnet, light usage) | +₹500–2,000 |
| **Total (with ML)** | **~₹10,740–13,240/mo** |

#### Option E — Vercel + Railway
| Item | Cost (₹/mo) |
|---|---|
| Vercel (Hobby/Free) | Free |
| Railway (Starter) | Free → ₹400 |
| Railway PostgreSQL | Included |
| Railway Redis | Included |
| **Total** | **₹0–400/mo** |

> 💡 **Hackathon tip:** Use Option E (Vercel + Railway) for the demo — it's free and takes ~15 minutes to set up.

---

## 15. Troubleshooting

### Common Issues

#### Backend won't start

```bash
# Check if port 8000 is already in use
# Linux/Mac:
lsof -i :8000
# Windows:
netstat -ano | findstr :8000

# Kill the process using the port
# Linux/Mac:
kill -9 <PID>
# Windows:
taskkill /PID <PID> /F

# Check Python version
python --version
# Needs 3.11+
```

#### Database connection fails

```bash
# Check PostgreSQL is running
docker compose ps

# Check connection string
python -c "from app.config import get_settings; print(get_settings().DATABASE_URL)"

# Test PostgreSQL connection
psql postgresql://sellersense:sellersense123@localhost:5432/sellersense

# If using SQLite, check file exists
ls -la backend/sellersense.db
```

#### CORS errors in browser

```
Access to XMLHttpRequest at 'http://localhost:8000/...' has been blocked by CORS policy
```

**Fix:** Add your frontend URL to CORS origins in `backend/app/main.py`:
```python
allow_origins=[
    "http://localhost:5173",
    "http://localhost:5174",
    "https://yourdomain.com",  # Add your production URL
],
```

#### JWT "Could not validate credentials"

```bash
# Verify the JWT_SECRET_KEY matches between:
# 1. Token creation (login endpoint)
# 2. Token validation (auth service)

# Check with:
python -c "from app.config import get_settings; print(get_settings().JWT_SECRET_KEY)"

# Common cause: .env file in wrong directory
# The .env file should be in the backend/ directory (where uvicorn runs)
```

#### Frontend shows blank page in production

```bash
# React Router needs all routes to serve index.html

# Nginx fix (already in the config above):
location / {
    try_files $uri $uri/ /index.html;
}

# S3/CloudFront fix:
# Add custom error response: 403/404 → /index.html with 200 status

# Vercel fix:
# Create frontend/vercel.json:
{
  "rewrites": [{ "source": "/(.*)", "destination": "/index.html" }]
}
```

#### npm install fails on Windows

```powershell
# Clear npm cache
npm cache clean --force

# Delete node_modules and reinstall
Remove-Item -Recurse -Force node_modules
Remove-Item package-lock.json
npm install
```

#### Docker PostgreSQL data persistence

```bash
# Data is stored in Docker volume "postgres_data"
# To backup:
docker exec sellersense-db pg_dump -U sellersense sellersense > backup.sql

# To restore:
docker exec -i sellersense-db psql -U sellersense sellersense < backup.sql
```

---

## Quick Reference — Deploy Commands

```bash
# ── LOCAL (Option A) ──
cd backend && pip install -r requirements.txt && python scripts/seed_data.py && uvicorn app.main:app --reload --port 8000
cd frontend && npm install && npm run dev

# ── DOCKER (Option B) ──
docker compose up -d
cd backend && uvicorn app.main:app --reload --port 8000
cd frontend && npm run dev

# ── VPS (Option C) ──
sudo systemctl restart sellersense-backend
sudo systemctl reload nginx

# ── AWS (Option D) ──
cd backend && docker build -t sellersense-backend . && docker push ECR_URL
aws ecs update-service --cluster sellersense-cluster --service sellersense-backend --force-new-deployment
cd frontend && npm run build && aws s3 sync dist/ s3://sellersense-frontend --delete

# ── VERCEL+RAILWAY (Option E) ──
cd frontend && vercel --prod
cd backend && railway up
```

---

*Built with ❤️ by Team DEKADIA for the AI for Bharat Hackathon — Powered by AWS*
