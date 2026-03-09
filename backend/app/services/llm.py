"""
LLM Service — Connects to real AI providers for the SellerSense Copilot.

Supported providers (in priority order):
  1. Groq   — FREE, fast (Llama 3.3 70B) — best for hackathon demo
  2. OpenAI — GPT-4o-mini (cheap) or GPT-4o
  3. AWS Bedrock — Claude 3 Sonnet (production)

Set ONE of these env vars to enable:
  GROQ_API_KEY=gsk_...
  OPENAI_API_KEY=sk-...
  AWS_ACCESS_KEY_ID + AWS_SECRET_ACCESS_KEY (for Bedrock)
"""

import httpx
import json
import logging
from typing import Optional
from app.config import get_settings

logger = logging.getLogger(__name__)

settings = get_settings()


# ── Provider: Groq (FREE — recommended for demo) ──

async def _call_groq(system_prompt: str, user_message: str) -> str:
    """Call Groq API (free, fast — uses Llama 3.3 70B)."""
    api_key = settings.GROQ_API_KEY
    if not api_key:
        raise ValueError("GROQ_API_KEY not set")

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                "temperature": 0.7,
                "max_tokens": 1024,
            },
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]


# ── Provider: OpenAI ──

async def _call_openai(system_prompt: str, user_message: str) -> str:
    """Call OpenAI API (GPT-4o-mini is very cheap)."""
    api_key = settings.OPENAI_API_KEY
    if not api_key:
        raise ValueError("OPENAI_API_KEY not set")

    model = settings.OPENAI_MODEL or "gpt-4o-mini"

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                "temperature": 0.7,
                "max_tokens": 1024,
            },
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]


# ── Provider: Google Gemini ──

async def _call_gemini(system_prompt: str, user_message: str) -> str:
    """Call Google Gemini API (free tier available)."""
    api_key = settings.GEMINI_API_KEY
    if not api_key:
        raise ValueError("GEMINI_API_KEY not set")

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={api_key}",
            headers={"Content-Type": "application/json"},
            json={
                "system_instruction": {"parts": [{"text": system_prompt}]},
                "contents": [
                    {"role": "user", "parts": [{"text": user_message}]},
                ],
                "generationConfig": {
                    "temperature": 0.7,
                    "maxOutputTokens": 1024,
                },
            },
        )
        response.raise_for_status()
        data = response.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]


# ── Provider: AWS Bedrock ──

async def _call_bedrock(system_prompt: str, user_message: str) -> str:
    """Call AWS Bedrock (Claude 3 Sonnet)."""
    try:
        import boto3
    except ImportError:
        raise ValueError("boto3 not installed — run: pip install boto3")

    if not settings.AWS_ACCESS_KEY_ID or not settings.AWS_SECRET_ACCESS_KEY:
        raise ValueError("AWS credentials not set")

    client = boto3.client(
        "bedrock-runtime",
        region_name=settings.AWS_REGION,
        aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
        aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
    )

    body = json.dumps({
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 1024,
        "system": system_prompt,
        "messages": [
            {"role": "user", "content": user_message},
        ],
        "temperature": 0.7,
    })

    response = client.invoke_model(
        modelId=settings.BEDROCK_MODEL_ID,
        body=body,
        contentType="application/json",
        accept="application/json",
    )

    result = json.loads(response["body"].read())
    return result["content"][0]["text"]


# ── Main function — auto-selects provider ──

PROVIDER_ORDER = [
    ("groq", _call_groq),
    ("openai", _call_openai),
    ("gemini", _call_gemini),
    ("bedrock", _call_bedrock),
]


def get_active_provider() -> Optional[str]:
    """Check which LLM provider is configured."""
    if getattr(settings, "GROQ_API_KEY", "") and settings.GROQ_API_KEY:
        return "groq"
    if getattr(settings, "OPENAI_API_KEY", "") and settings.OPENAI_API_KEY:
        return "openai"
    if getattr(settings, "GEMINI_API_KEY", "") and settings.GEMINI_API_KEY:
        return "gemini"
    if settings.AWS_ACCESS_KEY_ID and settings.AWS_SECRET_ACCESS_KEY:
        return "bedrock"
    return None


async def call_llm(system_prompt: str, user_message: str) -> Optional[str]:
    """
    Call the best available LLM provider.
    Returns the AI response string, or None if no provider is configured.
    """
    for name, fn in PROVIDER_ORDER:
        try:
            if name == "groq" and getattr(settings, "GROQ_API_KEY", "") and settings.GROQ_API_KEY:
                logger.info(f"Using LLM provider: Groq (Llama 3.3 70B)")
                return await fn(system_prompt, user_message)
            elif name == "openai" and getattr(settings, "OPENAI_API_KEY", "") and settings.OPENAI_API_KEY:
                logger.info(f"Using LLM provider: OpenAI ({settings.OPENAI_MODEL or 'gpt-4o-mini'})")
                return await fn(system_prompt, user_message)
            elif name == "gemini" and getattr(settings, "GEMINI_API_KEY", "") and settings.GEMINI_API_KEY:
                logger.info(f"Using LLM provider: Google Gemini")
                return await fn(system_prompt, user_message)
            elif name == "bedrock" and settings.AWS_ACCESS_KEY_ID and settings.AWS_SECRET_ACCESS_KEY:
                logger.info(f"Using LLM provider: AWS Bedrock ({settings.BEDROCK_MODEL_ID})")
                return await fn(system_prompt, user_message)
        except Exception as e:
            logger.warning(f"LLM provider '{name}' failed: {e}")
            continue

    return None
