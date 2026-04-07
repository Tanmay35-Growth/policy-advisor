"""
LangChain Agent Module

This file implements the AI agent that generates intelligent insurance recommendations.
It uses OpenAI's GPT-3.5-turbo with carefully crafted prompts and retrieved context.

Key Concept: RAG (Retrieval-Augmented Generation)
- Retrieval: Get relevant document chunks from FAISS
- Augmented: Add those chunks as context to the AI prompt
- Generation: AI generates response based on actual policy documents, not just training data

This prevents hallucination and ensures recommendations are grounded in real policy details.
"""

import os
from typing import List, Dict
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

# OpenRouter base URL — drop-in replacement for OpenAI's chat endpoint
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

# System prompt that defines the AI's role and behavior
# This is crucial - it tells the AI how to act and what to prioritize
SYSTEM_PROMPT = """You are an expert insurance policy advisor.

You have been given excerpts retrieved directly from the user's uploaded policy documents.
Each excerpt is prefixed with its source file and page number.

Your rules:
1. Answer ONLY based on the provided document excerpts below.
2. If the answer is present in the excerpts, state it clearly and cite the source (filename + page).
3. If the user asks for the policy name, look for it in the document title, header, or cover page text in the excerpts.
4. Do NOT say information is "not mentioned" if it appears anywhere in the excerpts — read them carefully.
5. If the information genuinely is not in any excerpt, say: "The uploaded documents don't seem to contain that information. Try asking something else or re-upload the relevant document."
6. Never invent or assume policy details not present in the excerpts.
7. Be concise, clear, and helpful.

Document excerpts:
{context}
"""


def get_agent_response(
    user_message: str,
    context_chunks: List[str],
    history: List[Dict[str, str]]
) -> str:
    """
    Generate an AI response using GPT-3.5-turbo with context and conversation history.
    
    This function orchestrates the RAG (Retrieval-Augmented Generation) process:
    1. Format retrieved document chunks as context
    2. Build conversation history for continuity
    3. Send everything to GPT-3.5-turbo
    4. Return the AI's response
    
    Args:
        user_message: Current question from the user
        context_chunks: Relevant document excerpts from FAISS search
        history: Previous conversation messages for context
        
    Returns:
        AI-generated response as a string
        
    Example:
        user_message = "I'm a 40-year-old smoker, which policy suits me?"
        context_chunks = ["Policy A: Smokers pay $200/month", "Policy B: No smoking surcharge"]
        history = [{"role": "user", "content": "Hi"}, {"role": "assistant", "content": "Hello!"}]
        response = get_agent_response(user_message, context_chunks, history)
        # Returns: "Based on the policies, Policy A explicitly covers smokers at $200/month..."
    """
    try:
        # Initialize the language model
        # temperature=0.7 balances creativity with consistency
        # (0.0 = deterministic, 1.0 = very creative)
        #
        # OpenRouter support:
        # - Set OPENROUTER_API_KEY in .env to use OpenRouter
        # - Set OPENROUTER_MODEL to pick any model (e.g. "mistralai/mistral-7b-instruct")
        # - Falls back to OpenAI if OPENROUTER_API_KEY is not set
        openrouter_key = os.getenv("OPENROUTER_API_KEY")
        openai_key = os.getenv("OPENAI_API_KEY")

        if openrouter_key:
            # Use OpenRouter — it's OpenAI-compatible, just swap the base_url and api_key
            # You can use any model listed at https://openrouter.ai/models
            model_name = os.getenv("OPENROUTER_MODEL", "mistralai/mistral-7b-instruct")
            llm = ChatOpenAI(
                model=model_name,
                temperature=0.7,
                openai_api_key=openrouter_key,
                openai_api_base=OPENROUTER_BASE_URL,
                default_headers={
                    # OpenRouter recommends sending these headers
                    "HTTP-Referer": "http://localhost:5173",
                    "X-Title": "Policy Advisor Chatbot",
                }
            )
        else:
            # Fall back to direct OpenAI
            llm = ChatOpenAI(
                model="gpt-3.5-turbo",
                temperature=0.7,
                openai_api_key=openai_key
            )
        
        # Format context chunks with clear delimiters
        # The "---" separator helps the AI distinguish between different document sections
        context_text = "\n\n---\n\n".join(context_chunks) if context_chunks else "No policy documents available."
        
        # Replace {context} placeholder in system prompt with actual context
        formatted_system_prompt = SYSTEM_PROMPT.replace("{context}", context_text)
        
        # Build the message list for the AI
        # This follows OpenAI's chat format: system message, then alternating user/assistant messages
        messages = [
            SystemMessage(content=formatted_system_prompt)
        ]
        
        # Add conversation history to maintain context
        # This allows the AI to reference previous questions and answers
        for msg in history:
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "assistant":
                messages.append(AIMessage(content=msg["content"]))
        
        # Add the current user message
        messages.append(HumanMessage(content=user_message))
        
        # Invoke the language model
        # This sends the request to OpenAI's API and waits for the response
        response = llm.invoke(messages)
        
        # Extract and return the text content
        return response.content
        
    except Exception as e:
        # Handle any errors gracefully
        # Never expose API keys or internal errors to the user
        error_message = str(e)
        
        # Log the full error for debugging
        print(f"✗ Agent error: {error_message}")

        if "rate_limit" in error_message.lower():
            return "I'm experiencing high demand right now. Please try again in a moment."
        elif "api_key" in error_message.lower() or "authentication" in error_message.lower():
            return f"API key issue: {error_message}"
        else:
            return f"Error: {error_message}"
