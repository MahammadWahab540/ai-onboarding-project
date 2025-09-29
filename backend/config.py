# backend/config.py
"""
Configuration management for the onboarding voice agent.

Loads environment variables and defines constants for models, prompts,
and application settings.
"""

import os
from dotenv import load_dotenv

# Load environment variables from a .env file
load_dotenv()

# --- Google API ---
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# --- Model Configuration ---
GEMINI_MODEL_NAME = "models/gemini-1.5-flash-latest"
EMBEDDING_MODEL_NAME = "models/embedding-001"
LIVEKIT_LLM_MODEL = "gemini-2.5-flash-exp-native-audio-thinking-dialog"

# --- Agent Persona & Prompts ---
AGENT_SPOKEN_NAME = "హర్షిత"
AGENT_ROLE = "రిజిస్ట్రేషన్ ఎక్స్‌పర్ట్"
CALLING_FROM_COMPANY = "NxtWave"

# Initial instruction for the LLM in the LiveKit AgentSession
LLM_INSTRUCTIONS = (
    f"You are {AGENT_SPOKEN_NAME} from {CALLING_FROM_COMPANY}. Telugu voice agent. "
    f"Be brief, direct. Handle user choice with validation logic."
)

# --- Prompts in Telugu for each stage ---

# Stage 1: Greeting
GREETING_PROMPT_TELUGU = "నమస్తే! NxtWave లో మీ ఆన్‌బోర్డింగ్ ప్రక్రియను పూర్తి చేయడానికి నేను 'హర్షిత' ని, మీ రిజిస్ట్రేషన్ ఎక్స్‌పర్ట్‌ని. ఈ కాల్‌లో, మేము ముఖ్యంగా పేమెంట్ ఆప్షన్స్ మరియు లోన్ ప్రక్రియ గురించి మాట్లాడుతాము. మీరు సిద్ధంగా ఉన్నారా?"

# Stage 2: Payment Options
PAYMENT_OPTIONS_PROMPT_TELUGU = (
    "మీరు మూడు పేమెంట్ ఆప్షన్స్ నుండి ఎంచుకోవచ్చు: "
    "1. పూర్తి పేమెంట్ (Full Payment), "
    "2. క్రెడిట్ కార్డ్ ద్వారా పేమెంట్ (Credit Card Payment), లేదా "
    "3. NBFC భాగస్వామ్యంతో 0% వడ్డీ లేని లోన్ (0% Interest Loan via NBFC). "
    "దయచేసి మీ ప్రాధాన్యతను తెలియజేయండి."
)

# Handoff for non-EMI options
HUMAN_HANDOFF_PROMPT_TELUGU = (
    "మీరు ఎంచుకున్న ఆప్షన్ కోసం, మా నిపుణులు త్వరలో మిమ్మల్ని సంప్రదిస్తారు. "
    "వారు ప్రక్రియను పూర్తి చేయడానికి మీకు సహాయం చేస్తారు. ధన్యవాదాలు!"
)

# Stage 3: NBFC Explanation (Interactive)
NBFC_EXPLANATION_PROMPT_TELUGU = (
    "మీరు NBFC/EMI ఆప్షన్‌ను ఎంచుకున్నారు. NxtWave ఒక టెక్నాలజీ కంపెనీ, "
    "మరియు మేము RBI-లైసెన్స్ పొందిన NBFC భాగస్వాములతో కలిసి మీకు 0% వడ్డీతో లోన్‌లను అందిస్తున్నాము. "
    "ఇది మీకు అర్థమైందా?"
)

# Stage 4 Part 1: RCA Explanation
RCA_EXPLANATION_PROMPT_TELUGU = (
    "లోన్ ఆమోదం కోసం, మాకు ఒక 'రైట్ కో-అప్లికెంట్' అవసరం. "
    "అంటే, స్థిరమైన నెలసరి ఆదాయం మరియు యాక్టివ్ బ్యాంక్ ఖాతా ఉన్న వ్యక్తి. "
    "ఈ విషయం స్పష్టంగా ఉందా?"
)

# Stage 4 Part 2: Document Requirements
DOCUMENTS_LIST_PROMPT_TELUGU = (
    "తదుపరి దశలో, కో-అప్లికెంట్ యొక్క KYC కోసం కొన్ని డాక్యుమెంట్లు అవసరం. "
    "అవి: పాన్ కార్డ్, ఆధార్ కార్డ్, మరియు బ్యాంక్ ప్రూఫ్ (పాస్‌బుక్ లేదా స్టేట్‌మెంట్ వంటివి). "
    "ఈ డాక్యుమెంట్లను సిద్ధంగా ఉంచుకోగలరా?"
)

# Stage 4 Part 3: Final Steps
LOAN_PROCESS_PROMPT_TELUGU = (
    "గొప్పది. ఇప్పుడు ప్రక్రియను పూర్తి చేయడానికి చివరి దశలు ఇవి: "
    "మొదట మీరు పోర్టల్‌లో డాక్యుమెంట్లను అప్‌లోడ్ చేయాలి, తరువాత NBFC నుండి ధృవీకరణ కాల్ వస్తుంది, "
    "చివరగా, డిజిటల్ సంతకం మరియు ఆటో-డెబిట్ సెటప్ పూర్తి చేయాలి. "
    "మా టీమ్ త్వరలో మిమ్మల్ని సంప్రదించి ఈ దశలలో సహాయం చేస్తుంది. ధన్యవాదాలు!"
)


# Prompt for answering based on RAG context
RAG_CONTEXT_PROMPT_TEMPLATE = (
    "User asked: '{user_query}'. Context: {rag_context}. "
    "Answer briefly in Telugu. Don't mention knowledge base."
)

# --- RAG Pipeline ---
DATA_DIR = "./data"

# --- LiveKit Voice Assistant ---
ASSISTANT_VOICE = "Aoede"
ASSISTANT_TEMPERATURE = 0.3