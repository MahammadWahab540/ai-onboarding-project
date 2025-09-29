# backend/main.py
"""
Main entry point for the voice agent backend service.

Initializes configuration, logging, services, and starts the LiveKit agent server.
"""

import asyncio
import logging

from livekit import agents
from livekit.agents import JobContext, WorkerOptions, AgentSession

import config
from agents.onboarding_agent import NxtWaveOnboardingAgent
from services import rag_service, llm_service
from utils import logging_config

# Initialize logging as the first step
logging_config.setup_logging()
logger = logging.getLogger(__name__)

async def entrypoint(ctx: JobContext):
    """
    The main entry point for the LiveKit agent.
    This function is called when a new job is created.
    """
    logger.info("Agent session starting...")

    # 1. Initialize RAG Pipeline
    query_engine = rag_service.initialize_rag_pipeline()

    # 2. Create LiveKit LLM instance
    livekit_llm = llm_service.create_livekit_llm()
    if not livekit_llm:
        logger.critical("Could not create LiveKit LLM. Aborting session.")
        return

    # 3. Create Agent Session
    session = AgentSession(llm=livekit_llm)

    # 4. Create and configure the agent instance
    agent = NxtWaveOnboardingAgent(
        query_engine=query_engine,
        instructions=config.LLM_INSTRUCTIONS
    )
    agent.agent_session = session  # Provide session access to the agent

    # 5. Start the agent session and connect to the room
    await session.start(room=ctx.room, agent=agent)
    await ctx.connect()
    logger.info(
        f"{config.AGENT_SPOKEN_NAME} connected to room: {ctx.room.name}"
    )

    # 6. Proactively start the conversation
    await agent.start_greeting(session)
    logger.info("Proactive greeting sent.")

async def main():
    """Main function to run the agent worker."""
    # Set GOOGLE_API_KEY if not already set by dotenv
    # Note: This is a fallback, prefer .env file for production
    if not config.GOOGLE_API_KEY:
        raise ValueError("GOOGLE_API_KEY is not set. Please set it in your .env file.")

    worker_options = WorkerOptions(entrypoint_fnc=entrypoint)
    agents.cli.run_app(worker_options)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Shutting down worker.")
    except Exception as e:
        logger.critical(f"Unhandled error in main: {e}", exc_info=True)

