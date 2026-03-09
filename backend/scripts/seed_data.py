"""
Seed script to populate the database with mock data for the SellerSense AI prototype.
Run: python scripts/seed_data.py
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import random
from datetime import datetime, timedelta, date
import numpy as np
from app.database import engine, SessionLocal, Base
from app.models import (
    User, UserRole, Product, SalesData, Review,
    CompetitorPrice, MarketplaceConnection, SentimentLabel
)
from app.services.auth import hash_password

# ── Indian context data ──

INDIAN_REGIONS = [
    "Maharashtra", "Delhi", "Karnataka", "Tamil Nadu", "Gujarat",
    "Rajasthan", "Uttar Pradesh", "West Bengal", "Kerala", "Telangana",
    "Punjab", "Haryana", "Bihar", "Madhya Pradesh",
]

INDIAN_FESTIVALS = {
    # month: (name, sales_multiplier)
    1: ("Republic Day Sale", 1.4),
    3: ("Holi", 1.3),
    8: ("Independence Day", 1.5),
    9: ("Navratri", 1.6),
    10: ("Dussehra", 1.7),
    11: ("Diwali", 2.0),
    12: ("Christmas/Year-End", 1.5),
}

PRODUCTS = [
    {
        "sku": "CTK-001",
        "name": "Cotton Kurta - Premium",
        "category": "Clothing",
        "brand": "DesiWear",
        "current_price": 899,
        "cost_price": 450,
        "mrp": 1299,
        "stock_quantity": 250,
        "marketplace": "amazon",
    },
    {
        "sku": "SLK-002",
        "name": "Silk Saree - Banarasi",
        "category": "Clothing",
        "brand": "DesiWear",
        "current_price": 2499,
        "cost_price": 1200,
        "mrp": 3499,
        "stock_quantity": 80,
        "marketplace": "amazon",
    },
    {
        "sku": "SPB-003",
        "name": "Spice Box - Masala Dabba",
        "category": "Kitchen",
        "brand": "IndiaKraft",
        "current_price": 699,
        "cost_price": 300,
        "mrp": 999,
        "stock_quantity": 500,
        "marketplace": "flipkart",
    },
    {
        "sku": "PHC-004",
        "name": "Phone Case - Printed Mandala",
        "category": "Accessories",
        "brand": "CaseCraft",
        "current_price": 299,
        "cost_price": 80,
        "mrp": 499,
        "stock_quantity": 1000,
        "marketplace": "meesho",
    },
    {
        "sku": "JWL-005",
        "name": "Oxidized Silver Jhumka Earrings",
        "category": "Jewelry",
        "brand": "TradGems",
        "current_price": 449,
        "cost_price": 150,
        "mrp": 699,
        "stock_quantity": 300,
        "marketplace": "amazon",
    },
    {
        "sku": "BAG-006",
        "name": "Jute Tote Bag - Eco Friendly",
        "category": "Bags",
        "brand": "EcoCarry",
        "current_price": 399,
        "cost_price": 120,
        "mrp": 599,
        "stock_quantity": 400,
        "marketplace": "flipkart",
    },
    {
        "sku": "TEA-007",
        "name": "Assam Premium Tea - 500g",
        "category": "Grocery",
        "brand": "ChaiMaster",
        "current_price": 349,
        "cost_price": 180,
        "mrp": 449,
        "stock_quantity": 600,
        "marketplace": "amazon",
    },
    {
        "sku": "YMT-008",
        "name": "Yoga Mat - Anti-Slip Premium",
        "category": "Fitness",
        "brand": "FitIndia",
        "current_price": 799,
        "cost_price": 350,
        "mrp": 1199,
        "stock_quantity": 150,
        "marketplace": "amazon",
    },
]

POSITIVE_REVIEWS_EN = [
    "Excellent quality product! Worth every penny. Highly recommended.",
    "Amazing fabric quality. Very comfortable to wear. Love it!",
    "Great product. Delivery was on time. Packaging was perfect.",
    "Best purchase I made this month. Quality is outstanding.",
    "Very satisfied with the product. Will buy again for sure.",
    "Good quality material. Color is exactly as shown. Happy customer!",
    "Wonderful product! My whole family loved it. Fast delivery too.",
    "Premium quality at affordable price. Better than expected!",
    "Absolutely love this product. Recommend to everyone.",
    "Perfect product. Delivery was superfast. Great packaging.",
]

NEGATIVE_REVIEWS_EN = [
    "Poor quality. Material is very cheap. Not as described.",
    "Delivery was extremely late. Took 15 days to arrive.",
    "Damaged product received. Packaging was terrible.",
    "Worst product ever. Quality is very bad. Want refund.",
    "Material quality is poor. Color faded after first wash.",
    "Product broken on arrival. Delivery delay of 10 days.",
    "Not worth the price. Cheap material. Defective product.",
    "Late delivery and damaged packaging. Very disappointed.",
    "Quality issues. Product looks nothing like the photos.",
    "Terrible experience. Late delivery, poor quality, bad packaging.",
]

NEUTRAL_REVIEWS_EN = [
    "Product is okay. Nothing special but does the job.",
    "Average quality. Expected better for this price.",
    "Decent product. Delivery was on time.",
    "It's alright. Not great, not bad.",
    "Product as described. Nothing exceptional.",
]

POSITIVE_REVIEWS_HI = [
    "बहुत अच्छा प्रोडक्ट है! कीमत के हिसाब से बहुत बढ़िया।",
    "शानदार गुणवत्ता। बहुत आरामदायक है। बहुत पसंद आया!",
    "बहुत बढ़िया सामान। समय पर डिलीवरी हुई। पैकेजिंग परफेक्ट थी।",
    "इस महीने की सबसे अच्छी खरीदारी। गुणवत्ता उत्कृष्ट है।",
    "प्रोडक्ट से बहुत संतुष्ट हूं। जरूर दोबारा खरीदूंगा।",
]

NEGATIVE_REVIEWS_HI = [
    "खराब गुणवत्ता। सामग्री बहुत सस्ती है। जैसा दिखाया वैसा नहीं है।",
    "डिलीवरी में बहुत देरी हुई। 15 दिन लग गए आने में।",
    "टूटा हुआ सामान मिला। पैकेजिंग बहुत खराब थी।",
    "सबसे बेकार प्रोडक्ट। गुणवत्ता बहुत खराब है। रिफंड चाहिए।",
    "सस्ता माल है। रंग पहली धुलाई में उतर गया। बहुत निराश हूं।",
]

REVIEWER_NAMES = [
    "Rajesh Kumar", "Priya Sharma", "Amit Patel", "Sneha Gupta",
    "Vikram Singh", "Anita Desai", "Rohit Verma", "Kavita Reddy",
    "Suresh Nair", "Deepika Joshi", "Manoj Tiwari", "Pooja Mishra",
    "Arun Bhatt", "Meera Iyer", "Sanjay Kapoor", "Nisha Agarwal",
    "Rahul Chauhan", "Sunita Rao", "Vivek Menon", "Geeta Pillai",
]


def seed_data():
    """Seed the database with mock data."""
    # Create all tables
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        print("🌱 Seeding database...")

        # ── Create Users ──
        print("  Creating users...")
        seller = User(
            email="seller@example.com",
            hashed_password=hash_password("password123"),
            full_name="Karthika Prakash",
            business_name="DEKADIA Marketplace",
            role=UserRole.ADMIN,
            is_active=True,
        )
        db.add(seller)

        manager = User(
            email="manager@example.com",
            hashed_password=hash_password("password123"),
            full_name="Amit Manager",
            business_name="DEKADIA Marketplace",
            role=UserRole.MANAGER,
            is_active=True,
        )
        db.add(manager)

        viewer = User(
            email="viewer@example.com",
            hashed_password=hash_password("password123"),
            full_name="Priya Viewer",
            business_name="DEKADIA Marketplace",
            role=UserRole.VIEWER,
            is_active=True,
        )
        db.add(viewer)
        db.flush()

        # ── Create Marketplace Connections ──
        print("  Creating marketplace connections...")
        for mp in ["amazon", "flipkart", "meesho"]:
            conn = MarketplaceConnection(
                user_id=seller.id,
                marketplace=mp,
                store_name=f"DEKADIA on {mp.title()}",
                is_active=True,
                last_sync_at=datetime.utcnow() - timedelta(hours=2),
            )
            db.add(conn)

        # ── Create Products ──
        print("  Creating products...")
        product_objects = []
        for p_data in PRODUCTS:
            product = Product(seller_id=seller.id, **p_data)
            db.add(product)
            product_objects.append(product)
        db.flush()

        # ── Generate Sales Data (365 days) ──
        print("  Generating 365 days of sales data...")
        today = date.today()
        for product in product_objects:
            base_daily_sales = random.randint(5, 30)

            for day_offset in range(365):
                sale_date = today - timedelta(days=364 - day_offset)
                month = sale_date.month

                # Apply festival multipliers
                multiplier = 1.0
                if month in INDIAN_FESTIVALS:
                    _, fest_mult = INDIAN_FESTIVALS[month]
                    multiplier = fest_mult

                # Weekend boost
                if sale_date.weekday() >= 5:
                    multiplier *= 1.15

                # Trend: slight upward
                trend = 1 + (day_offset / 365) * 0.15

                # Random noise
                noise = random.uniform(0.7, 1.3)

                qty = max(1, int(base_daily_sales * multiplier * trend * noise))
                revenue = round(qty * product.current_price * random.uniform(0.92, 1.0), 2)
                region = random.choice(INDIAN_REGIONS)

                sale = SalesData(
                    product_id=product.id,
                    date=sale_date,
                    quantity_sold=qty,
                    revenue=revenue,
                    region=region,
                    marketplace=product.marketplace,
                    promotions_active=(month in INDIAN_FESTIVALS),
                )
                db.add(sale)

        # ── Generate Reviews ──
        print("  Generating reviews...")
        for product in product_objects:
            num_reviews = random.randint(40, 80)
            for _ in range(num_reviews):
                # Weighted sentiment: 55% positive, 15% neutral, 30% negative
                sentiment_roll = random.random()
                if sentiment_roll < 0.55:
                    lang = random.choice(["en", "en", "en", "hi"])
                    text = random.choice(POSITIVE_REVIEWS_HI if lang == "hi" else POSITIVE_REVIEWS_EN)
                    rating = random.choice([4, 4, 5, 5, 5])
                    sentiment = SentimentLabel.POSITIVE
                    score = random.uniform(0.7, 0.95)
                elif sentiment_roll < 0.70:
                    text = random.choice(NEUTRAL_REVIEWS_EN)
                    lang = "en"
                    rating = random.choice([3, 3, 3, 4])
                    sentiment = SentimentLabel.NEUTRAL
                    score = random.uniform(0.4, 0.6)
                else:
                    lang = random.choice(["en", "en", "en", "hi"])
                    text = random.choice(NEGATIVE_REVIEWS_HI if lang == "hi" else NEGATIVE_REVIEWS_EN)
                    rating = random.choice([1, 1, 2, 2, 3])
                    sentiment = SentimentLabel.NEGATIVE
                    score = random.uniform(0.65, 0.95)

                review_date = today - timedelta(days=random.randint(0, 180))
                region = random.choice(INDIAN_REGIONS)

                review = Review(
                    product_id=product.id,
                    reviewer_name=random.choice(REVIEWER_NAMES),
                    rating=rating,
                    title=text[:50],
                    text=text,
                    language=lang,
                    sentiment=sentiment,
                    sentiment_score=round(score, 3),
                    aspect_quality=round(random.uniform(0.3, 0.9), 3),
                    aspect_delivery=round(random.uniform(0.3, 0.9), 3),
                    aspect_packaging=round(random.uniform(0.3, 0.9), 3),
                    review_date=review_date,
                    region=region,
                    is_verified=random.random() > 0.3,
                )
                db.add(review)

        # ── Generate Competitor Prices ──
        print("  Generating competitor prices...")
        competitor_names = [
            "RajTraders", "IndiaStore24", "DesiDirect",
            "ValueBazaar", "ShopIndia", "MegaDeal",
        ]
        for product in product_objects:
            for comp_name in random.sample(competitor_names, random.randint(2, 4)):
                price_offset = random.uniform(-0.15, 0.15)
                comp_price = CompetitorPrice(
                    product_id=product.id,
                    competitor_name=comp_name,
                    competitor_price=round(product.current_price * (1 + price_offset), 2),
                    marketplace=random.choice(["amazon", "flipkart", "meesho"]),
                    scraped_at=datetime.utcnow() - timedelta(hours=random.randint(1, 48)),
                )
                db.add(comp_price)

        db.commit()
        print("\n✅ Database seeded successfully!")
        print(f"   • 3 users (seller@example.com / password123)")
        print(f"   • {len(product_objects)} products")
        print(f"   • ~{365 * len(product_objects)} sales records")
        print(f"   • ~{sum(random.randint(40, 80) for _ in product_objects)} reviews")
        print(f"   • Competitor pricing data")
        print(f"\n🚀 Ready to go! Start the backend with:")
        print(f"   uvicorn app.main:app --reload --port 8000")

    except Exception as e:
        db.rollback()
        print(f"\n❌ Error seeding database: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_data()
