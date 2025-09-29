# backend/services/rag_service.py
"""
Service layer for the Retrieval-Augmented Generation (RAG) pipeline.

Handles document loading, indexing, and querying using LlamaIndex.
"""

import logging
from typing import Optional

from llama_index.core import (
    VectorStoreIndex,
    SimpleDirectoryReader,
    Settings,
    QueryBundle,
)
from llama_index.core.query_engine import BaseQueryEngine
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding

import config
from services import llm_service

logger = logging.getLogger(__name__)

def initialize_rag_pipeline() -> Optional[BaseQueryEngine]:
    """
    Initializes the RAG pipeline using LlamaIndex.

    It loads documents, configures the LLM and embedding models,
    creates a vector store index, and returns a query engine.

    Returns:
        Optional[BaseQueryEngine]: The initialized query engine, or None on failure.
    """
    logger.info("Initializing RAG pipeline...")
    try:
        # Configure LLM and embedding model
        Settings.llm = llm_service.create_llm()
        if not Settings.llm:
            raise ValueError("Failed to create LLM for RAG pipeline.")

        Settings.embed_model = GoogleGenAIEmbedding(
            model_name=config.EMBEDDING_MODEL_NAME, api_key=config.GOOGLE_API_KEY
        )

        # Load documents
        logger.info(f"Loading documents from directory: {config.DATA_DIR}")
        documents = SimpleDirectoryReader(config.DATA_DIR).load_data()
        if not documents:
            logger.warning(
                f"No documents found in '{config.DATA_DIR}'. RAG will be inactive."
            )
            return None

        # Create index and query engine
        logger.info("Creating vector store index from documents...")
        index = VectorStoreIndex.from_documents(documents)
        query_engine = index.as_query_engine()
        logger.info("RAG pipeline initialized successfully.")
        return query_engine

    except Exception as e:
        logger.error(f"Failed to initialize RAG pipeline: {e}", exc_info=True)
        return None

async def query_rag_pipeline(
    query_engine: BaseQueryEngine, query_text: str
) -> Optional[str]:
    """
    Asynchronously queries the RAG pipeline.

    Args:
        query_engine (BaseQueryEngine): The query engine to use.
        query_text (str): The user's query.

    Returns:
        Optional[str]: The response from the RAG pipeline, or None on failure.
    """
    logger.info(f"Querying RAG pipeline with: '{query_text}'")
    try:
        response = await query_engine.aquery(QueryBundle(query_text))
        return str(response)
    except Exception as e:
        logger.error(f"Error querying RAG pipeline: {e}", exc_info=True)
        return None

