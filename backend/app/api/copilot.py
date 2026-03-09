from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
import json
import re
import logging
from app.database import get_db
from app.models import Product, SalesData, Review, User, SentimentLabel, CompetitorPrice
from app.schemas import CopilotMessage, CopilotResponse
from app.services.auth import get_current_user
from app.services.llm import call_llm, get_active_provider

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/copilot", tags=["AI Business Copilot"])

# ── Region mapping ──
REGIONS = [
    "Maharashtra", "Delhi", "Karnataka", "Tamil Nadu", "Gujarat",
    "Rajasthan", "Uttar Pradesh", "West Bengal", "Kerala", "Telangana",
    "Bihar", "Madhya Pradesh", "Punjab", "Haryana",
]


def extract_entities(message: str) -> dict:
    """Extract entities from the message."""
    entities = {}
    message_lower = message.lower()

    for region in REGIONS:
        if region.lower() in message_lower:
            entities["region"] = region
            break

    time_match = re.search(r"(\d+)\s*(days?|din|months?|mahine|weeks?|hafte)", message_lower)
    if time_match:
        entities["time_period"] = f"{time_match.group(1)} {time_match.group(2)}"

    hindi_pattern = re.search(r"[\u0900-\u097F]", message)
    entities["language"] = "hi" if hindi_pattern else "en"

    return entities


def gather_business_context(user: User, db: Session, entities: dict) -> str:
    """
    Gather ALL relevant business data from the database and format it as
    a context string that will be injected into the LLM system prompt.
    """
    context_parts = []

    # ── Seller's Products ──
    products = db.query(Product).filter(Product.seller_id == user.id).all()
    if products:
        context_parts.append("## Seller's Products")
        for p in products:
            context_parts.append(
                f"- **{p.name}** (SKU: {p.sku}): ₹{p.current_price:,.0f}, "
                f"Cost: ₹{p.cost_price:,.0f}, Stock: {p.stock_quantity} units, "
                f"Category: {p.category}, Platform: {p.marketplace}"
            )
    else:
        context_parts.append("(No products found for this seller)")

    # ── Sales Data (last 30 days summary) ──
    thirty_days_ago = datetime.utcnow().date() - timedelta(days=30)
    recent_sales = (
        db.query(
            Product.name,
            func.sum(SalesData.quantity_sold).label("qty"),
            func.sum(SalesData.revenue).label("rev"),
        )
        .join(Product, SalesData.product_id == Product.id)
        .filter(Product.seller_id == user.id)
        .filter(SalesData.date >= thirty_days_ago)
        .group_by(Product.name)
        .all()
    )
    if recent_sales:
        context_parts.append("\n## Sales Last 30 Days (per product)")
        total_rev = 0
        total_qty = 0
        for s in recent_sales:
            context_parts.append(f"- {s.name}: {int(s.qty)} units, ₹{float(s.rev):,.0f} revenue")
            total_rev += float(s.rev)
            total_qty += int(s.qty)
        context_parts.append(f"- **TOTAL**: {total_qty} units, ₹{total_rev:,.0f} revenue")

    # ── Sales Trend (weekly for last 8 weeks) ──
    eight_weeks_ago = datetime.utcnow().date() - timedelta(days=56)
    weekly_sales = (
        db.query(
            SalesData.date,
            func.sum(SalesData.quantity_sold).label("qty"),
            func.sum(SalesData.revenue).label("rev"),
        )
        .join(Product, SalesData.product_id == Product.id)
        .filter(Product.seller_id == user.id)
        .filter(SalesData.date >= eight_weeks_ago)
        .group_by(SalesData.date)
        .order_by(SalesData.date)
        .all()
    )
    if weekly_sales:
        # Aggregate into weeks
        weeks = {}
        for s in weekly_sales:
            week_num = (s.date - eight_weeks_ago).days // 7
            if week_num not in weeks:
                weeks[week_num] = {"qty": 0, "rev": 0}
            weeks[week_num]["qty"] += int(s.qty)
            weeks[week_num]["rev"] += float(s.rev)

        context_parts.append("\n## Weekly Sales Trend (last 8 weeks)")
        for wk in sorted(weeks.keys()):
            context_parts.append(f"- Week {wk+1}: {weeks[wk]['qty']} units, ₹{weeks[wk]['rev']:,.0f}")

        # Determine trend
        week_keys = sorted(weeks.keys())
        if len(week_keys) >= 2:
            last_wk = weeks[week_keys[-1]]["qty"]
            prev_wk = weeks[week_keys[-2]]["qty"]
            if last_wk < prev_wk * 0.85:
                context_parts.append("📉 **Trend: DECLINING** (last week significantly lower)")
            elif last_wk > prev_wk * 1.15:
                context_parts.append("📈 **Trend: GROWING** (last week significantly higher)")
            else:
                context_parts.append("➡️ **Trend: STABLE**")

    # ── Review Sentiment ──
    reviews = (
        db.query(Review)
        .join(Product, Review.product_id == Product.id)
        .filter(Product.seller_id == user.id)
        .all()
    )
    if reviews:
        total = len(reviews)
        pos = sum(1 for r in reviews if r.sentiment == SentimentLabel.POSITIVE)
        neg = sum(1 for r in reviews if r.sentiment == SentimentLabel.NEGATIVE)
        neu = total - pos - neg
        avg_rating = sum(r.rating or 3 for r in reviews) / total

        context_parts.append(f"\n## Customer Reviews Summary")
        context_parts.append(f"- Total: {total} reviews, Avg Rating: {avg_rating:.1f}/5")
        context_parts.append(f"- Positive: {pos} ({pos/total*100:.0f}%), Negative: {neg} ({neg/total*100:.0f}%), Neutral: {neu}")

        # Sample recent negative reviews for context
        neg_reviews = [r for r in reviews if r.sentiment == SentimentLabel.NEGATIVE]
        if neg_reviews:
            context_parts.append("- Recent negative review samples:")
            for r in neg_reviews[:5]:
                context_parts.append(f"  • \"{r.text[:120]}\" (Rating: {r.rating}/5)")

    # ── Competitor Pricing ──
    if products:
        comp_data = []
        for p in products[:5]:  # Top 5 products
            competitors = db.query(CompetitorPrice).filter(CompetitorPrice.product_id == p.id).all()
            if competitors:
                avg_comp = sum(c.competitor_price for c in competitors) / len(competitors)
                min_comp = min(c.competitor_price for c in competitors)
                max_comp = max(c.competitor_price for c in competitors)
                comp_names = ", ".join(set(c.competitor_name for c in competitors))
                comp_data.append(
                    f"- {p.name}: Your price ₹{p.current_price:,.0f} | "
                    f"Competitors avg ₹{avg_comp:,.0f} (range ₹{min_comp:,.0f}-₹{max_comp:,.0f}) | "
                    f"Competitors: {comp_names}"
                )
        if comp_data:
            context_parts.append("\n## Competitor Pricing")
            context_parts.extend(comp_data)

    # ── Forecast (simple projection) ──
    if recent_sales:
        total_30d = sum(int(s.qty) for s in recent_sales)
        projected = int(total_30d * 1.05)
        context_parts.append(f"\n## Demand Forecast")
        context_parts.append(f"- Last 30 days: {total_30d} units sold")
        context_parts.append(f"- Next 30 days projection: ~{projected} units (5% growth assumed)")

    return "\n".join(context_parts)


def build_system_prompt(business_context: str, language: str) -> str:
    """Build the full system prompt with business context."""

    lang_instruction = ""
    if language == "hi":
        lang_instruction = (
            "The user is writing in Hindi. Respond in Hindi (Devanagari script) "
            "mixed with English business terms where appropriate (Hinglish). "
            "Use Indian number formatting (lakhs, crores) for large amounts."
        )
    else:
        lang_instruction = (
            "Respond in English. Use Indian number formatting (₹, lakhs, crores) "
            "where appropriate."
        )

    return f"""You are **SellerSense AI Copilot** — an expert AI business advisor for Indian MSME marketplace sellers.

## Your Role
- You help small and medium sellers on Amazon India, Flipkart, Meesho, and JioMart
- You analyze their sales data, customer reviews, pricing, and competition
- You give clear, actionable, data-backed business recommendations
- You are friendly, professional, and speak like a knowledgeable business mentor

## Response Style
- Use emojis sparingly (📊 💰 📈 📉 ⚠️ 💡) to make responses visual
- Use **bold** for key numbers and insights
- Keep responses concise but informative (200-400 words max)
- Always end with 1-3 actionable recommendations
- {lang_instruction}

## Important Rules
- ONLY use the business data provided below — do NOT make up numbers
- If data is missing for something the user asks, say so honestly
- When discussing prices, always use ₹ symbol
- Consider Indian business context: festivals (Diwali, Navratri), GST, COD preferences, tier-2/3 city growth
- If the user asks something unrelated to e-commerce/business, politely redirect

## Seller's Business Data (REAL DATA — use this for your analysis):
{business_context}

---
Now respond to the seller's question using the above data."""


# ── Fallback for when no LLM is configured ──

def generate_fallback_response(message: str, entities: dict, business_context: str) -> dict:
    """Generate a helpful response even without an LLM, using the business context."""
    language = entities.get("language", "en")

    if language == "hi":
        reply = (
            "🤖 **AI कोपायलट सक्रिय करें!**\n\n"
            "अभी मैं बेसिक मोड में हूं। पूर्ण AI सुझाव पाने के लिए:\n\n"
            "**मुफ्त विकल्प:**\n"
            "1. [Groq Console](https://console.groq.com) पर जाएं (Google से साइन इन)\n"
            "2. API Key बनाएं\n"
            "3. Backend `.env` फाइल में जोड़ें: `GROQ_API_KEY=gsk_your_key`\n"
            "4. Server रीस्टार्ट करें\n\n"
            "**आपके बिज़नेस का त्वरित सारांश:**\n\n"
            f"{business_context[:500]}\n\n"
            "💡 पूर्ण AI विश्लेषण के लिए ऊपर दिए गए स्टेप्स का पालन करें।"
        )
    else:
        reply = (
            "🤖 **Activate Full AI Copilot!**\n\n"
            "I'm running in basic mode. To get full AI-powered advice:\n\n"
            "**Free option (Groq — Llama 3.3 70B):**\n"
            "1. Go to [console.groq.com](https://console.groq.com)\n"
            "2. Sign in with Google & create an API key\n"
            "3. Add to your `backend/.env` file: `GROQ_API_KEY=gsk_your_key`\n"
            "4. Restart the backend server\n\n"
            "**Other options:** Set `OPENAI_API_KEY` or `GEMINI_API_KEY`\n\n"
            "---\n"
            "**Quick summary from your data:**\n\n"
            f"{business_context[:600]}\n\n"
            "💡 Enable an LLM provider above for full conversational AI analysis!"
        )

    return {
        "reply": reply,
        "intent": "SETUP_REQUIRED",
        "charts": [],
        "recommendations": [
            "Get free API key from console.groq.com",
            "Add GROQ_API_KEY to backend/.env file",
            "Restart backend server for AI-powered responses"
        ],
    }


@router.post("/chat", response_model=CopilotResponse)
async def chat(
    request: CopilotMessage,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    message = request.message
    entities = extract_entities(message)
    language = entities.get("language", "en")

    # Gather real business data from database
    business_context = gather_business_context(current_user, db, entities)

    # Build system prompt with the real data
    system_prompt = build_system_prompt(business_context, language)

    # Try to get response from real LLM
    provider = get_active_provider()

    if provider:
        logger.info(f"Copilot using LLM provider: {provider}")
        try:
            ai_reply = await call_llm(system_prompt, message)
            if ai_reply:
                return CopilotResponse(
                    reply=ai_reply,
                    intent=f"AI_{provider.upper()}",
                    charts=[],
                    recommendations=[],
                )
        except Exception as e:
            logger.error(f"LLM call failed: {e}")
            # Fall through to fallback
    else:
        logger.warning("No LLM provider configured — using fallback response")

    # Fallback when no LLM is available
    fallback = generate_fallback_response(message, entities, business_context)
    return CopilotResponse(
        reply=fallback["reply"],
        intent=fallback.get("intent"),
        charts=fallback.get("charts"),
        recommendations=fallback.get("recommendations"),
    )


@router.get("/provider")
async def get_llm_provider(current_user: User = Depends(get_current_user)):
    """Check which LLM provider is active."""
    provider = get_active_provider()
    return {
        "provider": provider,
        "active": provider is not None,
        "message": f"Using {provider}" if provider else "No LLM configured — set GROQ_API_KEY, OPENAI_API_KEY, or GEMINI_API_KEY in .env",
    }
