from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
import csv
import io
from app.database import get_db
from app.models import Product, SalesData, Review, User, SentimentLabel
from app.schemas import DashboardMetrics
from app.services.auth import get_current_user

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/dashboard", response_model=DashboardMetrics)
def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    seller_id = current_user.id

    # Total revenue & orders
    sales_agg = (
        db.query(
            func.sum(SalesData.revenue).label("total_revenue"),
            func.sum(SalesData.quantity_sold).label("total_orders"),
        )
        .join(Product, SalesData.product_id == Product.id)
        .filter(Product.seller_id == seller_id)
        .first()
    )
    total_revenue = float(sales_agg.total_revenue or 0)
    total_orders = int(sales_agg.total_orders or 0)

    # Total products
    total_products = db.query(func.count(Product.id)).filter(
        Product.seller_id == seller_id, Product.is_active == True
    ).scalar() or 0

    # Average rating
    avg_rating = (
        db.query(func.avg(Review.rating))
        .join(Product, Review.product_id == Product.id)
        .filter(Product.seller_id == seller_id)
        .scalar() or 0.0
    )

    # Revenue trend (last 30 days)
    thirty_days_ago = datetime.utcnow().date() - timedelta(days=30)
    revenue_trend = (
        db.query(
            SalesData.date,
            func.sum(SalesData.revenue).label("revenue"),
            func.sum(SalesData.quantity_sold).label("orders"),
        )
        .join(Product, SalesData.product_id == Product.id)
        .filter(Product.seller_id == seller_id, SalesData.date >= thirty_days_ago)
        .group_by(SalesData.date)
        .order_by(SalesData.date)
        .all()
    )
    revenue_trend_data = [
        {"date": r.date.isoformat(), "revenue": float(r.revenue), "orders": int(r.orders)}
        for r in revenue_trend
    ]

    # Top products by revenue
    top_products = (
        db.query(
            Product.id,
            Product.name,
            func.sum(SalesData.revenue).label("revenue"),
            func.sum(SalesData.quantity_sold).label("units_sold"),
        )
        .join(SalesData, SalesData.product_id == Product.id)
        .filter(Product.seller_id == seller_id)
        .group_by(Product.id, Product.name)
        .order_by(func.sum(SalesData.revenue).desc())
        .limit(5)
        .all()
    )
    top_products_data = [
        {"id": p.id, "name": p.name, "revenue": float(p.revenue), "units_sold": int(p.units_sold)}
        for p in top_products
    ]

    # Regional breakdown
    regional = (
        db.query(
            SalesData.region,
            func.sum(SalesData.revenue).label("revenue"),
            func.sum(SalesData.quantity_sold).label("orders"),
        )
        .join(Product, SalesData.product_id == Product.id)
        .filter(Product.seller_id == seller_id, SalesData.region.isnot(None))
        .group_by(SalesData.region)
        .order_by(func.sum(SalesData.revenue).desc())
        .all()
    )
    regional_data = [
        {"region": r.region, "revenue": float(r.revenue), "orders": int(r.orders)}
        for r in regional
    ]

    # Recent reviews
    recent_reviews = (
        db.query(Review)
        .join(Product, Review.product_id == Product.id)
        .filter(Product.seller_id == seller_id)
        .order_by(Review.review_date.desc())
        .limit(5)
        .all()
    )
    recent_reviews_data = [
        {
            "product_id": r.product_id,
            "reviewer": r.reviewer_name,
            "rating": r.rating,
            "text": r.text[:150],
            "sentiment": r.sentiment.value if r.sentiment else "unknown",
            "date": r.review_date.isoformat() if r.review_date else None,
        }
        for r in recent_reviews
    ]

    return DashboardMetrics(
        total_revenue=total_revenue,
        total_orders=total_orders,
        total_products=total_products,
        avg_rating=round(float(avg_rating), 2),
        revenue_trend=revenue_trend_data,
        top_products=top_products_data,
        regional_breakdown=regional_data,
        recent_reviews=recent_reviews_data,
    )


@router.get("/products")
def get_products(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    products = (
        db.query(Product)
        .filter(Product.seller_id == current_user.id, Product.is_active == True)
        .all()
    )
    return [
        {
            "id": p.id,
            "sku": p.sku,
            "name": p.name,
            "category": p.category,
            "brand": p.brand,
            "current_price": p.current_price,
            "cost_price": p.cost_price,
            "mrp": p.mrp,
            "stock_quantity": p.stock_quantity,
            "marketplace": p.marketplace,
            "image_url": p.image_url,
        }
        for p in products
    ]


@router.get("/reports/export")
def export_report(
    format: str = Query(default="csv", regex="^(csv|json)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Export sales report as CSV or JSON."""
    sales = (
        db.query(SalesData, Product.name, Product.sku)
        .join(Product, SalesData.product_id == Product.id)
        .filter(Product.seller_id == current_user.id)
        .order_by(SalesData.date.desc())
        .limit(1000)
        .all()
    )

    if format == "csv":
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Date", "Product", "SKU", "Quantity", "Revenue", "Region"])
        for sale, name, sku in sales:
            writer.writerow([
                sale.date.isoformat(),
                name,
                sku,
                sale.quantity_sold,
                sale.revenue,
                sale.region or "",
            ])
        output.seek(0)
        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=sales_report.csv"},
        )

    return [
        {
            "date": sale.date.isoformat(),
            "product": name,
            "sku": sku,
            "quantity": sale.quantity_sold,
            "revenue": sale.revenue,
            "region": sale.region,
        }
        for sale, name, sku in sales
    ]
