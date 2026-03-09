from sqlalchemy import (
    Column, Integer, String, Float, DateTime, Text, Boolean,
    ForeignKey, Enum as SQLEnum, JSON, Date
)
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    MANAGER = "manager"
    VIEWER = "viewer"


class SentimentLabel(str, enum.Enum):
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    business_name = Column(String(255))
    role = Column(SQLEnum(UserRole), default=UserRole.VIEWER)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    products = relationship("Product", back_populates="seller")
    marketplace_connections = relationship("MarketplaceConnection", back_populates="user")


class MarketplaceConnection(Base):
    __tablename__ = "marketplace_connections"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    marketplace = Column(String(50), nullable=False)  # amazon, flipkart, meesho
    store_name = Column(String(255))
    access_token = Column(Text)
    refresh_token = Column(Text)
    is_active = Column(Boolean, default=True)
    last_sync_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="marketplace_connections")


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    seller_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    sku = Column(String(100), index=True, nullable=False)
    name = Column(String(500), nullable=False)
    category = Column(String(255))
    brand = Column(String(255))
    current_price = Column(Float, nullable=False)
    cost_price = Column(Float)
    mrp = Column(Float)
    stock_quantity = Column(Integer, default=0)
    marketplace = Column(String(50))
    marketplace_product_id = Column(String(255))
    image_url = Column(String(500))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    seller = relationship("User", back_populates="products")
    sales = relationship("SalesData", back_populates="product")
    reviews = relationship("Review", back_populates="product")
    competitor_prices = relationship("CompetitorPrice", back_populates="product")


class SalesData(Base):
    __tablename__ = "sales_data"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    date = Column(Date, nullable=False, index=True)
    quantity_sold = Column(Integer, default=0)
    revenue = Column(Float, default=0.0)
    region = Column(String(100))
    marketplace = Column(String(50))
    promotions_active = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    product = relationship("Product", back_populates="sales")


class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    reviewer_name = Column(String(255))
    rating = Column(Integer)  # 1-5
    title = Column(String(500))
    text = Column(Text, nullable=False)
    language = Column(String(10), default="en")  # en, hi
    sentiment = Column(SQLEnum(SentimentLabel))
    sentiment_score = Column(Float)
    aspect_quality = Column(Float)
    aspect_delivery = Column(Float)
    aspect_packaging = Column(Float)
    review_date = Column(Date)
    region = Column(String(100))
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    product = relationship("Product", back_populates="reviews")


class CompetitorPrice(Base):
    __tablename__ = "competitor_prices"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    competitor_name = Column(String(255), nullable=False)
    competitor_price = Column(Float, nullable=False)
    marketplace = Column(String(50))
    scraped_at = Column(DateTime, default=datetime.utcnow)

    product = relationship("Product", back_populates="competitor_prices")


class ForecastResult(Base):
    __tablename__ = "forecast_results"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    horizon_days = Column(Integer, nullable=False)
    model_used = Column(String(100))
    predictions = Column(JSON)  # [{date, predicted_qty, lower, upper}]
    mape = Column(Float)
    mae = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    action = Column(String(255), nullable=False)
    details = Column(Text)
    ip_address = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)
