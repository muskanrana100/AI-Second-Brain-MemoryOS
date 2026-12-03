
import os
import time
import streamlit as st

from dotenv import load_dotenv
from google import genai

from backend.database import get_user_profile


# -----------------------------------
# ENVIRONMENT CONFIGURATION
# -----------------------------------

load_dotenv()

# Read Streamlit Cloud secrets safely
try:
    streamlit_secrets = st.secrets
except Exception:
    streamlit_secrets = {}

# Read API key from local .env or Streamlit Cloud
API_KEY = (
    os.getenv("GEMINI_API_KEY")
    or streamlit_secrets.get("GEMINI_API_KEY")
)

# Read model configuration
MODEL_NAME = (
    os.getenv("GEMINI_MODEL")
    or streamlit_secrets.get(
        "GEMINI_MODEL",
        "gemini-3.5-flash-lite"
    )
)

MAX_RETRIES = 3
RETRY_DELAY = 2

RETRYABLE_ERRORS = [
    "429", "500", "502", "503", "504",
    "RESOURCE_EXHAUSTED", "UNAVAILABLE",
    "DEADLINE_EXCEEDED", "INTERNAL"
]

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. "
        "Check your .env file or Streamlit Cloud secrets."
    )

client = genai.Client(api_key=API_KEY)


# -----------------------------------
# PERSONAL PROFILE CONTEXT
# -----------------------------------

def prepare_profile_context():

    profile = get_user_profile()

    fields = {
        "Name": profile.get("name"),
        "Learning preferences": profile.get("learning_preferences"),
        "Interests": profile.get("interests"),
        "Career goals": profile.get("career_goals"),
        "Preferred response style": profile.get("response_style")
    }

    profile_text = []

    for label, value in fields.items():

        if value and str(value).strip():
            profile_text.append(f"{label}: {value}")

    return "\n".join(profile_text)


# -----------------------------------
# PREPARE RETRIEVED KNOWLEDGE
# -----------------------------------

def prepare_context(results):

    context = ""

    for index, result in enumerate(results, start=1):

        metadata = result.get("metadata", {})

        title = metadata.get("title", "Untitled")
        category = metadata.get("category", "Unknown")
        content = result.get("content", "")

        context += (
            f"\n\nMemory {index}\n"
            f"Title: {title}\n"
            f"Category: {category}\n"
            f"Information: {content}\n"
        )

    return context


# -----------------------------------
# PREPARE CHAT HISTORY
# -----------------------------------

def prepare_chat_history(chat_history):

    history_text = ""

    if chat_history:

        for message in chat_history[-6:]:

            role = message.get("role", "user")
            content = message.get("content", "")

            history_text += f"\n{role.upper()}: {content}"

    return history_text


# -----------------------------------
# PREPARE SOURCE REFERENCES
# -----------------------------------

def prepare_sources(results):

    sources = []
    seen_sources = set()

    for result in results:

        metadata = result.get("metadata", {})

        title = metadata.get("title", "Untitled")
        category = metadata.get("category", "Unknown")
        record_type = metadata.get("record_type", "unknown")
        item_id = result.get("id")

        source_key = (record_type, item_id)

        if source_key in seen_sources:
            continue

        seen_sources.add(source_key)

        sources.append({
            "title": title,
            "category": category,
            "record_type": record_type,
            "id": item_id
        })

    return sources


# -----------------------------------
# GENERATE AI ANSWER
# -----------------------------------

def generate_answer(question, results, chat_history=None):

    context = prepare_context(results)

    history_text = prepare_chat_history(chat_history)

    sources = prepare_sources(results)

    profile_context = prepare_profile_context()

    prompt = f"""
You are MemoryOS, an intelligent personal AI assistant.

Your purpose is to help the user understand,
organize and use their personal knowledge.

PERSONAL PROFILE:
{profile_context if profile_context else "No personal profile has been provided."}

PERSONAL KNOWLEDGE RETRIEVED:
{context if context else "No relevant saved records were retrieved."}

PREVIOUS CONVERSATION:
{history_text}

USER QUESTION:
{question}

IMPORTANT RULES:

1. Use the personal profile to adapt explanations,
   examples and recommendations when relevant.

2. Use retrieved personal knowledge when answering
   questions about the user's saved information.

3. Never invent personal facts or saved records.

4. Clearly distinguish saved information from
   general knowledge and recommendations.

5. If relevant personal information is unavailable,
   say that it was not found.

6. Use conversation history to understand follow-up
   questions and references.

7. Be honest. Never claim that something was saved
   unless the application actually saved it.

8. Provide beginner-friendly, clear explanations
   when appropriate.

9. Follow the user's preferred response style
   when it is relevant.

10. Never reveal API keys, credentials or secrets.

YOUR ANSWER:
"""

    for attempt in range(MAX_RETRIES):

        try:

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            if response.text:
                answer = response.text.strip()
            else:
                answer = (
                    "Gemini returned an empty response. "
                    "Please try again."
                )

            break

        except Exception as error:

            error_message = str(error).upper()

            is_retryable = any(
                code in error_message
                for code in RETRYABLE_ERRORS
            )

            if not is_retryable:

                raise RuntimeError(
                    "Gemini request failed. Check your "
                    "model configuration and API settings."
                ) from None

            if attempt == MAX_RETRIES - 1:

                raise RuntimeError(
                    "Gemini is temporarily unavailable "
                    "after 3 attempts. Please try later."
                ) from None

            wait_time = RETRY_DELAY * (2 ** attempt)

            print(
                f"Gemini temporarily unavailable. "
                f"Retrying in {wait_time} seconds..."
            )

            time.sleep(wait_time)

    # --------------------------------
    # APPEND SOURCE REFERENCES
    # --------------------------------

    answer += "\n\n---\n\n"
    answer += "### 📚 Retrieved Sources\n\n"

    if sources:

        for source in sources:

            answer += (
                f"- **{source['title']}** "
                f"({source['category']})\n"
            )

    else:

        answer += (
            "No relevant personal records were retrieved. "
            "This response uses general knowledge."
        )

    return answer
