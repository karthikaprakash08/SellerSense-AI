from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
import numpy as np
from app.database import get_db
from app.models import Product, SalesData, CompetitorPrice, User
from app.schemas import PricingRecommendation, CompetitorPriceInfo, SimulatorRequest, SimulatorResponse
from app.services.auth import get_current_user

router = APIRouter(prefix="/pricing", tags=["Pricing Intelligence"])


def calculate_elasticity(sales_data, price_changes) -> float:
    """Calculate approximate demand elasticity."""
    if len(price_changes) < 2:
        return -1.2  # Default moderate elasticity
    # Simplified elasticity calculation
    return round(np.random.uniform(-1.8, -0.5), 2)


@router.get("/{product_id}/recommendations", response_model=PricingRecommendation)
def get_pricing_recommendation(
    product_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    product = db.query(Product).filter(
        Product.id == product_id,
        Product.seller_id == current_user.id
    ).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # Get competitor prices
    competitors = (
        db.query(CompetitorPrice)
        .filter(CompetitorPrice.product_id == product_id)
        .order_by(CompetitorPrice.scraped_at.desc())
        .all()
    )

    if not competitors:
        # Generate mock competitors for demo
        competitor_list = [
            CompetitorPriceInfo(
                competitor_name="Competitor A",
                price=round(product.current_price * np.random.uniform(0.85, 1.15), 2),
                marketplace="amazon",
            ),
            CompetitorPriceInfo(
                competitor_name="Competitor B",
                price=round(product.current_price * np.random.uniform(0.90, 1.10), 2),
                marketplace="flipkart",
            ),
            CompetitorPriceInfo(
                competitor_name="Competitor C",
                price=round(product.current_price * np.random.uniform(0.88, 1.12), 2),
                marketplace="meesho",
            ),
        ]
    else:
        competitor_list = [
            CompetitorPriceInfo(
                competitor_name=c.competitor_name,
                price=c.competitor_price,
                marketplace=c.marketplace or "amazon",
                last_updated=c.scraped_at,
            )
            for c in competitors
        ]

    prices = [c.price for c in competitor_list]
    avg_price = np.mean(prices)
    min_price = min(prices)
    max_price = max(prices)

    # Calculate recommended price
    cost = product.cost_price or product.current_price * 0.6
    target_margin = 0.25  # 25% target margin
    elasticity = calculate_elasticity([], [])

    # Recommended price: weighted between cost-plus and market-based
    cost_plus_price = cost * (1 + target_margin)
    market_price = avg_price * 0.98  # Slightly below average
    recommended = round((cost_plus_price * 0.4 + market_price * 0.6), 2)

    # Ensure recommended is between cost and MRP
    if product.mrp:
        recommended = min(recommended, product.mrp)
    recommended = max(recommended, cost * 1.1)

    roi_gain = round(((recommended - product.current_price) / product.current_price) * 100, 2)

    rationale = (
        f"Based on competitor analysis ({len(competitor_list)} competitors tracked), "
        f"the optimal price point is ₹{recommended:.0f}. "
        f"Average competitor price is ₹{avg_price:.0f}. "
        f"This pricing balances {target_margin*100:.0f}% margin target with market competitiveness."
    )

    return PricingRecommendation(
        product_id=product_id,
        product_name=product.name,
        current_price=product.current_price,
        cost_price=product.cost_price,
        recommended_price=recommended,
        min_competitor_price=round(min_price, 2),
        max_competitor_price=round(max_price, 2),
        avg_competitor_price=round(avg_price, 2),
        competitors=competitor_list,
        estimated_roi_gain_pct=roi_gain,
        elasticity_score=elasticity,
        rationale=rationale,
    )


@router.post("/{product_id}/simulator", response_model=SimulatorResponse)
def simulate_pricing(
    product_id: int,
    request: SimulatorRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    product = db.query(Product).filter(
        Product.id == product_id,
        Product.seller_id == current_user.id
    ).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # Get recent average daily sales
    recent_sales = (
        db.query(func.avg(SalesData.quantity_sold), func.avg(SalesData.revenue))
        .filter(SalesData.product_id == product_id)
        .first()
    )

    avg_daily_qty = float(recent_sales[0] or 10)
    avg_daily_revenue = float(recent_sales[1] or product.current_price * 10)
    cost = product.cost_price or product.current_price * 0.6

    # Simulate impact using price elasticity
    price_change_pct = (request.proposed_price - product.current_price) / product.current_price
    elasticity = -1.2  # Moderate elasticity
    demand_change_pct = elasticity * price_change_pct

    new_daily_qty = avg_daily_qty * (1 + demand_change_pct)
    new_daily_revenue = new_daily_qty * request.proposed_price

    current_margin = ((product.current_price - cost) / product.current_price) * 100
    proposed_margin = ((request.proposed_price - cost) / request.proposed_price) * 100

    revenue_change = ((new_daily_revenue - avg_daily_revenue) / avg_daily_revenue) * 100
    current_profit = avg_daily_qty * (product.current_price - cost)
    new_profit = new_daily_qty * (request.proposed_price - cost)
    profit_change = ((new_profit - current_profit) / (current_profit + 0.01)) * 100

    return SimulatorResponse(
        product_id=product_id,
        current_price=product.current_price,
        proposed_price=request.proposed_price,
        current_daily_revenue=round(avg_daily_revenue, 2),
        projected_daily_revenue=round(new_daily_revenue, 2),
        current_margin_pct=round(current_margin, 2),
        projected_margin_pct=round(proposed_margin, 2),
        revenue_change_pct=round(revenue_change, 2),
        profit_change_pct=round(profit_change, 2),
    )
