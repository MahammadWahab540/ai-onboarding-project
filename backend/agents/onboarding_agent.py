# backend/agents/onboarding_agent.py
"""
Contains the main NxtWaveOnboardingAgent class and its logic.

This agent orchestrates the conversation flow, manages state,
and interacts with backend services like RAG.
"""

import json
import logging
from enum import Enum
from typing import Optional

from livekit import agents
from livekit.agents import AgentSession, ChatContext, ChatMessage
from llama_index.core.query_engine import BaseQueryEngine

import config
from services import rag_service

logger = logging.getLogger(__name__)

# A comprehensive list of confirmation keywords in English and Telugu transliteration
CONFIRMATION_KEYWORDS = (
    "yes", "yeah", "yep", "sure", "ok", "okay", "alright", "i understand",
    "understand", "got it", "makes sense", "sounds good", "proceed", "continue",
    "go ahead", "i'm ready", "im ready", "ready", "let's do it", "lets do it",
    "let's proceed", "lets proceed", "let's continue", "lets continue",
    # Telugu transliterations
    "avni", "avunu", "sare", "ardhamaindi", "munduku vellu", "vellandi", "siddham"
)


class ConversationState(Enum):
    """Represents the current stage of the onboarding conversation."""
    GREETING = "greeting"
    PAYMENT_SELECTION = "payment_selection"
    NBFC_EXPLANATION = "nbfc_explanation"
    RCA_EXPLANATION = "rca_explanation"
    DOCUMENTS_LIST = "documents_list"
    LOAN_PROCESS = "loan_process"
    ENDED = "ended"


class NxtWaveOnboardingAgent(agents.Agent):
    """
    The main onboarding agent for NxtWave.
    Manages the conversation flow through a state machine.
    """
    def __init__(
        self,
        query_engine: Optional[BaseQueryEngine],
        instructions: str,
    ):
        super().__init__(instructions=instructions)
        self.query_engine = query_engine
        self.state: ConversationState = ConversationState.GREETING
        self.user_payment_choice: Optional[str] = None
        self.agent_session: Optional[AgentSession] = None

    async def start_greeting(self, agent_session: AgentSession):
        """A method to proactively start the conversation."""
        self.agent_session = agent_session
        await self._transition_to_greeting(ChatContext(session=agent_session))

    async def on_user_turn_completed(
        self, turn_ctx: ChatContext, new_message: ChatMessage
    ):
        """
        Handles the logic after a user has finished speaking.
        Acts as a state machine, delegating to the appropriate handler.
        """
        raw_user_query = new_message.text_content()
        user_query = raw_user_query.lower()
        logger.info(f"User said: '{user_query}' in state: {self.state.value}")

        # State-based routing
        state_handlers = {
            ConversationState.GREETING: self._handle_greeting_confirmation,
            ConversationState.PAYMENT_SELECTION: self._handle_payment_selection,
            ConversationState.NBFC_EXPLANATION: self._handle_nbfc_confirmation,
            ConversationState.RCA_EXPLANATION: self._handle_rca_confirmation,
            ConversationState.DOCUMENTS_LIST: self._handle_documents_confirmation,
            ConversationState.LOAN_PROCESS: self._handle_loan_process_confirmation,
        }

        handler = state_handlers.get(self.state)

        if handler:
            await handler(turn_ctx, user_query)
        elif "?" in raw_user_query and self.query_engine:
            await self._handle_rag_query(turn_ctx, user_query)
        else:
            await turn_ctx.session.generate_reply(
                instructions="In Telugu, ask the user to repeat or clarify as their input was not understood."
            )

    # --- Transition Methods ---

    async def _transition_to_greeting(self, turn_ctx: ChatContext):
        logger.info("Transitioning to GREETING state.")
        self.state = ConversationState.GREETING
        await turn_ctx.session.generate_reply(instructions=config.GREETING_PROMPT_TELUGU)

    async def _transition_to_payment_selection(self, turn_ctx: ChatContext):
        logger.info("Transitioning to PAYMENT_SELECTION state.")
        self.state = ConversationState.PAYMENT_SELECTION
        await turn_ctx.session.generate_reply(instructions=config.PAYMENT_OPTIONS_PROMPT_TELUGU)

    async def _transition_to_human_assistance(self, turn_ctx: ChatContext):
        logger.info("Transitioning to human assistance.")
        self.state = ConversationState.ENDED
        await turn_ctx.session.generate_reply(instructions=config.HUMAN_HANDOFF_PROMPT_TELUGU)
        await self._send_data_to_frontend({"status": "ended", "message": "human_assistance_required"})

    async def _transition_to_nbfc_explanation(self, turn_ctx: ChatContext):
        logger.info("Transitioning to NBFC_EXPLANATION state.")
        self.state = ConversationState.NBFC_EXPLANATION
        await turn_ctx.session.generate_reply(instructions=config.NBFC_EXPLANATION_PROMPT_TELUGU)

    async def _transition_to_rca_explanation(self, turn_ctx: ChatContext):
        logger.info("Transitioning to RCA_EXPLANATION state.")
        self.state = ConversationState.RCA_EXPLANATION
        await turn_ctx.session.generate_reply(instructions=config.RCA_EXPLANATION_PROMPT_TELUGU)

    async def _transition_to_documents_list(self, turn_ctx: ChatContext):
        logger.info("Transitioning to DOCUMENTS_LIST state.")
        self.state = ConversationState.DOCUMENTS_LIST
        await turn_ctx.session.generate_reply(instructions=config.DOCUMENTS_LIST_PROMPT_TELUGU)

    async def _transition_to_loan_process(self, turn_ctx: ChatContext):
        logger.info("Transitioning to LOAN_PROCESS state.")
        self.state = ConversationState.LOAN_PROCESS
        await turn_ctx.session.generate_reply(instructions=config.LOAN_PROCESS_PROMPT_TELUGU)

    async def _finalize_onboarding(self, turn_ctx: ChatContext):
        logger.info("Finalizing onboarding.")
        self.state = ConversationState.ENDED
        await self._send_data_to_frontend({"status": "ended", "message": "kyc_process_next"})
        # The LOAN_PROCESS_PROMPT_TELUGU already contains the closing message.
        # No need to generate another reply here.

    # --- Confirmation Handler Methods ---

    async def _handle_greeting_confirmation(self, turn_ctx: ChatContext, user_query: str):
        if any(keyword in user_query for keyword in CONFIRMATION_KEYWORDS):
            await self._transition_to_payment_selection(turn_ctx)
        else:
            await turn_ctx.session.generate_reply(instructions=config.GREETING_PROMPT_TELUGU)

    async def _handle_payment_selection(self, turn_ctx: ChatContext, user_query: str):
        if self._validate_and_set_payment_choice(user_query):
            if self.user_payment_choice in ["credit_card", "full_payment"]:
                await self._transition_to_human_assistance(turn_ctx)
            elif self.user_payment_choice == "nbfc_emi":
                await self._transition_to_nbfc_explanation(turn_ctx)
        else:
            await turn_ctx.session.generate_reply(instructions=config.PAYMENT_OPTIONS_PROMPT_TELUGU)

    async def _handle_nbfc_confirmation(self, turn_ctx: ChatContext, user_query: str):
        if any(keyword in user_query for keyword in CONFIRMATION_KEYWORDS):
            await self._transition_to_rca_explanation(turn_ctx)
        else:
            await turn_ctx.session.generate_reply(instructions=config.NBFC_EXPLANATION_PROMPT_TELUGU)

    async def _handle_rca_confirmation(self, turn_ctx: ChatContext, user_query: str):
        if any(keyword in user_query for keyword in CONFIRMATION_KEYWORDS):
            await self._transition_to_documents_list(turn_ctx)
        else:
            await turn_ctx.session.generate_reply(instructions=config.RCA_EXPLANATION_PROMPT_TELUGU)
            
    async def _handle_documents_confirmation(self, turn_ctx: ChatContext, user_query: str):
        if any(keyword in user_query for keyword in CONFIRMATION_KEYWORDS):
            await self._transition_to_loan_process(turn_ctx)
        else:
            await turn_ctx.session.generate_reply(instructions=config.DOCUMENTS_LIST_PROMPT_TELUGU)

    async def _handle_loan_process_confirmation(self, turn_ctx: ChatContext, user_query: str):
        # This is the final step, any confirmation moves to end the call.
        await self._finalize_onboarding(turn_ctx)

    # --- Utility Methods ---

    async def _handle_rag_query(self, turn_ctx: ChatContext, user_query: str):
        logger.info("User asked a question, querying RAG pipeline...")
        rag_response = await rag_service.query_rag_pipeline(self.query_engine, user_query)
        if rag_response:
            rag_prompt = config.RAG_CONTEXT_PROMPT_TEMPLATE.format(user_query=user_query, rag_context=rag_response)
            await turn_ctx.session.generate_reply(instructions=rag_prompt)
        else:
            await turn_ctx.session.generate_reply(instructions="In Telugu, say: 'క్షమించండి, మీ ప్రశ్నకు నాకు సమాధానం దొరకలేదు.'")

    def _validate_and_set_payment_choice(self, user_query: str) -> bool:
        if any(keyword in user_query for keyword in ["credit card", "credit", "card"]):
            self.user_payment_choice = "credit_card"
            return True
        if any(keyword in user_query for keyword in ["full payment", "full", "upfront", "one time"]):
            self.user_payment_choice = "full_payment"
            return True
        if any(keyword in user_query for keyword in ["emi", "loan", "nbfc", "installment", "monthly"]):
            self.user_payment_choice = "nbfc_emi"
            return True
        return False

    async def _send_data_to_frontend(self, data: dict):
        if self.agent_session and self.agent_session.room:
            try:
                payload = json.dumps(data)
                await self.agent_session.room.local_participant.publish_data(payload.encode(), reliable=True)
                logger.info(f"Sent data to frontend: {payload}")
            except Exception as e:
                logger.error(f"Failed to send data to frontend: {e}", exc_info=True)