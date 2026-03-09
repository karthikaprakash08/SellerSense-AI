from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from collections import Counter
import re
from app.database import get_db
from app.models import Product, Review, User, SentimentLabel
from app.schemas import SentimentSummary, ReviewSentiment, IssueClusters
from app.services.auth import get_current_user

router = APIRouter(prefix="/sentiment", tags=["Sentiment Analysis"])

# Keywords for simple rule-based sentiment (prototype fallback)
POSITIVE_KEYWORDS = {
    "en": ["great", "excellent", "amazing", "good", "love", "perfect", "best", "wonderful", "fantastic", "happy", "satisfied", "quality", "recommend"],
    "hi": ["अच्छा", "बहुत अच्छा", "शानदार", "बढ़िया", "प्यार", "खुश", "संतुष्ट", "उत्कृष्ट", "बेहतरीन"]
}
NEGATIVE_KEYWORDS = {
    "en": ["bad", "terrible", "worst", "poor", "broken", "damaged", "defective", "late", "delay", "disappointed", "refund", "waste", "horrible", "cheap"],
    "hi": ["खराब", "बेकार", "टूटा", "देरी", "निराश", "बुरा", "गंदा", "धोखा", "रद्दी"]
}

DELIVERY_KEYWORDS = ["delivery", "shipping", "late", "delay", "arrived", "courier", "packed", "डिलीवरी", "देरी", "शिपिंग"]
QUALITY_KEYWORDS = ["quality", "material", "fabric", "build", "durable", "defective", "broken", "गुणवत्ता", "कपड़ा", "टूटा"]
PACKAGING_KEYWORDS = ["packaging", "packed", "box", "damaged", "wrap", "पैकेजिंग", "बॉक्स", "डैमेज"]


def analyze_sentiment_simple(text: str, language: str = "en") -> dict:
    """Simple rule-based sentiment analysis for prototype."""
    text_lower = text.lower()
    pos_count = sum(1 for w in POSITIVE_KEYWORDS.get(language, POSITIVE_KEYWORDS["en"]) if w in text_lower)
    neg_count = sum(1 for w in NEGATIVE_KEYWORDS.get(language, NEGATIVE_KEYWORDS["en"]) if w in text_lower)
    # Also check English keywords for Hindi text
    if language == "hi":
        pos_count += sum(1 for w in POSITIVE_KEYWORDS["en"] if w in text_lower)
        neg_count += sum(1 for w in NEGATIVE_KEYWORDS["en"] if w in text_lower)

    if pos_count > neg_count:
        sentiment = SentimentLabel.POSITIVE
        score = min(0.95, 0.6 + pos_count * 0.1)
    elif neg_count > pos_count:
        sentiment = SentimentLabel.NEGATIVE
        score = min(0.95, 0.6 + neg_count * 0.1)
    else:
        sentiment = SentimentLabel.NEUTRAL
        score = 0.5

    # Aspect scores
    delivery_score = 0.5
    quality_score = 0.5
    packaging_score = 0.5

    for kw in DELIVERY_KEYWORDS:
        if kw in text_lower:
            delivery_score = 0.3 if sentiment == SentimentLabel.NEGATIVE else 0.8
            break
    for kw in QUALITY_KEYWORDS:
        if kw in text_lower:
            quality_score = 0.3 if sentiment == SentimentLabel.NEGATIVE else 0.8
            break
    for kw in PACKAGING_KEYWORDS:
        if kw in text_lower:
            packaging_score = 0.3 if sentiment == SentimentLabel.NEGATIVE else 0.8
            break

    return {
        "sentiment": sentiment,
        "score": round(score, 3),
        "aspect_quality": round(quality_score, 3),
        "aspect_delivery": round(delivery_score, 3),
        "aspect_packaging": round(packaging_score, 3),
    }


@router.get("/summary/{seller_id}", response_model=SentimentSummary)
def get_sentiment_summary(
    seller_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Get all reviews for seller's products
    reviews = (
        db.query(Review)
        .join(Product, Review.product_id == Product.id)
        .filter(Product.seller_id == seller_id)
        .all()
    )

    if not reviews:
        raise HTTPException(status_code=404, detail="No reviews found")

    # Analyze unprocessed reviews
    for review in reviews:
        if not review.sentiment:
            result = analyze_sentiment_simple(review.text, review.language or "en")
            review.sentiment = result["sentiment"]
            review.sentiment_score = result["score"]
            review.aspect_quality = result["aspect_quality"]
            review.aspect_delivery = result["aspect_delivery"]
            review.aspect_packaging = result["aspect_packaging"]
    db.commit()

    total = len(reviews)
    pos = sum(1 for r in reviews if r.sentiment == SentimentLabel.POSITIVE)
    neg = sum(1 for r in reviews if r.sentiment == SentimentLabel.NEGATIVE)
    neu = total - pos - neg

    avg_rating = sum(r.rating or 3 for r in reviews) / total
    avg_quality = sum(r.aspect_quality or 0.5 for r in reviews) / total
    avg_delivery = sum(r.aspect_delivery or 0.5 for r in reviews) / total
    avg_packaging = sum(r.aspect_packaging or 0.5 for r in reviews) / total

    # Trending issues
    negative_reviews = [r for r in reviews if r.sentiment == SentimentLabel.NEGATIVE]
    issue_words = []
    for r in negative_reviews:
        text_lower = r.text.lower()
        if any(kw in text_lower for kw in DELIVERY_KEYWORDS):
            issue_words.append("Delivery Delays")
        if any(kw in text_lower for kw in QUALITY_KEYWORDS):
            issue_words.append("Quality Issues")
        if any(kw in text_lower for kw in PACKAGING_KEYWORDS):
            issue_words.append("Packaging Problems")

    trending = [item for item, _ in Counter(issue_words).most_common(5)]

    return SentimentSummary(
        seller_id=seller_id,
        total_reviews=total,
        positive_count=pos,
        neutral_count=neu,
        negative_count=neg,
        positive_pct=round(pos / total * 100, 1),
        neutral_pct=round(neu / total * 100, 1),
        negative_pct=round(neg / total * 100, 1),
        avg_rating=round(avg_rating, 2),
        avg_quality_score=round(avg_quality, 3),
        avg_delivery_score=round(avg_delivery, 3),
        avg_packaging_score=round(avg_packaging, 3),
        trending_issues=trending,
    )


@router.get("/issues/{product_id}", response_model=IssueClusters)
def get_issue_clusters(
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

    reviews = (
        db.query(Review)
        .filter(
            Review.product_id == product_id,
            Review.sentiment == SentimentLabel.NEGATIVE
        )
        .all()
    )

    # Cluster issues by keywords
    clusters = {}
    for review in reviews:
        text_lower = review.text.lower()
        categorized = False
        if any(kw in text_lower for kw in DELIVERY_KEYWORDS):
            clusters.setdefault("Delivery Issues", []).append(review.text[:100])
            categorized = True
        if any(kw in text_lower for kw in QUALITY_KEYWORDS):
            clusters.setdefault("Quality Complaints", []).append(review.text[:100])
            categorized = True
        if any(kw in text_lower for kw in PACKAGING_KEYWORDS):
            clusters.setdefault("Packaging Problems", []).append(review.text[:100])
            categorized = True
        if not categorized:
            clusters.setdefault("Other Issues", []).append(review.text[:100])

    cluster_list = [
        {"issue": issue, "count": len(examples), "examples": examples[:3]}
        for issue, examples in sorted(clusters.items(), key=lambda x: -len(x[1]))
    ]

    return IssueClusters(
        product_id=product_id,
        product_name=product.name,
        clusters=cluster_list,
    )


@router.get("/reviews/{product_id}")
def get_product_reviews(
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

    reviews = (
        db.query(Review)
        .filter(Review.product_id == product_id)
        .order_by(Review.review_date.desc())
        .limit(100)
        .all()
    )

    # Analyze any unprocessed
    for review in reviews:
        if not review.sentiment:
            result = analyze_sentiment_simple(review.text, review.language or "en")
            review.sentiment = result["sentiment"]
            review.sentiment_score = result["score"]
            review.aspect_quality = result["aspect_quality"]
            review.aspect_delivery = result["aspect_delivery"]
            review.aspect_packaging = result["aspect_packaging"]
    db.commit()

    return [ReviewSentiment.model_validate(r) for r in reviews]
