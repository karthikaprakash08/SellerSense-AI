from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime, date
from enum import Enum


# ── Auth Schemas ──

class UserRole(str, Enum):
    ADMIN = "admin"
    MANAGER = "manager"
    VIEWER = "viewer"


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserResponse"


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    business_name: Optional[str] = None
    role: UserRole
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class UserCreate(BaseModel):
    email: str
    password: str
    full_name: str
    business_name: Optional[str] = None
    role: UserRole = UserRole.VIEWER


# ── Product Schemas ──

class ProductResponse(BaseModel):
    id: int
    sku: str
    name: str
    category: Optional[str] = None
    brand: Optional[str] = None
    current_price: float
    cost_price: Optional[float] = None
    mrp: Optional[float] = None
    stock_quantity: int
    marketplace: Optional[str] = None
    image_url: Optional[str] = None
    is_active: bool

    class Config:
        from_attributes = True


# ── Forecast Schemas ──

class ForecastPoint(BaseModel):
    date: str
    predicted_qty: float
    lower_bound: float
    upper_bound: float


class ForecastResponse(BaseModel):
    product_id: int
    product_name: str
    horizon_days: int
    model_used: str
    predictions: List[ForecastPoint]
    mape: Optional[float] = None
    mae: Optional[float] = None
    accuracy_pct: Optional[float] = None


# ── Pricing Schemas ──

class CompetitorPriceInfo(BaseModel):
    competitor_name: str
    price: float
    marketplace: str
    last_updated: Optional[datetime] = None


class PricingRecommendation(BaseModel):
    product_id: int
    product_name: str
    current_price: float
    cost_price: Optional[float] = None
    recommended_price: float
    min_competitor_price: float
    max_competitor_price: float
    avg_competitor_price: float
    competitors: List[CompetitorPriceInfo]
    estimated_roi_gain_pct: float
    elasticity_score: float
    rationale: str


class SimulatorRequest(BaseModel):
    product_id: int
    proposed_price: float


class SimulatorResponse(BaseModel):
    product_id: int
    current_price: float
    proposed_price: float
    current_daily_revenue: float
    projected_daily_revenue: float
    current_margin_pct: float
    projected_margin_pct: float
    revenue_change_pct: float
    profit_change_pct: float


# ── Sentiment Schemas ──

class SentimentLabel(str, Enum):
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"


class SentimentSummary(BaseModel):
    seller_id: int
    total_reviews: int
    positive_count: int
    neutral_count: int
    negative_count: int
    positive_pct: float
    neutral_pct: float
    negative_pct: float
    avg_rating: float
    avg_quality_score: float
    avg_delivery_score: float
    avg_packaging_score: float
    trending_issues: List[str]


class ReviewSentiment(BaseModel):
    id: int
    reviewer_name: Optional[str] = None
    rating: Optional[int] = None
    title: Optional[str] = None
    text: str
    language: str
    sentiment: Optional[SentimentLabel] = None
    sentiment_score: Optional[float] = None
    aspect_quality: Optional[float] = None
    aspect_delivery: Optional[float] = None
    aspect_packaging: Optional[float] = None
    review_date: Optional[date] = None

    class Config:
        from_attributes = True


class IssueClusters(BaseModel):
    product_id: int
    product_name: str
    clusters: List[dict]


# ── Copilot Schemas ──

class CopilotMessage(BaseModel):
    message: str
    language: Optional[str] = "auto"


class CopilotResponse(BaseModel):
    reply: str
    intent: Optional[str] = None
    charts: Optional[List[dict]] = None
    recommendations: Optional[List[str]] = None


# ── Dashboard Schemas ──

class DashboardMetrics(BaseModel):
    total_revenue: float
    total_orders: int
    total_products: int
    avg_rating: float
    revenue_trend: List[dict]
    top_products: List[dict]
    regional_breakdown: List[dict]
    recent_reviews: List[dict]
    forecast_accuracy: Optional[float] = None


# ── Datasync Schemas ──

class SyncStatus(BaseModel):
    marketplace: str
    status: str
    last_sync: Optional[datetime] = None
    records_synced: int
    message: str
