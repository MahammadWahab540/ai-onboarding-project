# backend/services/llm_service.py
"""
Service layer for interacting with Large Language Models (LLMs).

Handles all direct communication with the Google Gemini API.
"""

import logging
from typing import Optional

from llama_index.llms.google_genai import GoogleGenAI
from livekit.plugins import google

import config

logger = logging.getLogger(__name__)

def create_llm() -> Optional[GoogleGenAI]:
    """
    Creates and configures an instance of the GoogleGenAI LLM.

    Returns:
        Optional[GoogleGenAI]: An instance of the LLM, or None if the API key is missing.
    """
    if not config.GOOGLE_API_KEY:
        logger.error("GOOGLE_API_KEY is not set. LLM service cannot be initialized.")
        return None

    logger.info(f"Initializing GoogleGenAI with model: {config.GEMINI_MODEL_NAME}")
    return GoogleGenAI(model=config.GEMINI_MODEL_NAME, api_key=config.GOOGLE_API_KEY)

def create_livekit_llm() -> Optional[google.beta.realtime.RealtimeModel]:
    """
    Creates and configures an instance of the LiveKit RealtimeModel for voice interaction.

    Returns:
        Optional[google.beta.realtime.RealtimeModel]: An instance of the LiveKit LLM, or None if the API key is missing.
    """
    if not config.GOOGLE_API_KEY:
        logger.error("GOOGLE_API_KEY is not set. LiveKit LLM cannot be initialized.")
        return None

    logger.info(f"Initializing LiveKit RealtimeModel with model: {config.LIVEKIT_LLM_MODEL}")
    return google.beta.realtime.RealtimeModel(
        model=config.LIVEKIT_LLM_MODEL,
        voice=config.ASSISTANT_VOICE,
        temperature=config.ASSISTANT_TEMPERATURE,
        instructions=config.LLM_INSTRUCTIONS,
    )

