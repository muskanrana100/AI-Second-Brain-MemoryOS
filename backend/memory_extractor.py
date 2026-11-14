
import json
import re

from backend.gemini_client import client, MODEL_NAME


# -----------------------------------
# MEMORY EXTRACTION
# -----------------------------------

def extract_memory_candidates(user_message):

    if not user_message or not user_message.strip():
        return []

    prompt = f"""
You are the memory extraction engine of MemoryOS.

Analyze the USER MESSAGE and identify useful,
long-term personal information explicitly stated by the user.

Extract only information such as:

1. Learning preferences
2. Career goals
3. Long-term interests
4. Ongoing projects
5. Stable work or study preferences
6. Other useful, non-sensitive personal preferences

STRICT RULES:

- Extract only facts explicitly stated by the user.
- Never invent or assume personal information.
- Do not extract ordinary questions or requests.
- Do not extract temporary activities or one-time tasks.
- Do not extract passwords, API keys, secrets or account identifiers.
- Do not extract sensitive personal information.
- Do not store medical, religious, political or sexual information.
- Avoid duplicate or repetitive memories.
- If nothing useful is present, return an empty list.

Return ONLY valid JSON in this exact structure:

{{
    "memories": [
        {{
            "title": "Short descriptive title",
            "content": "The explicitly stated information",
            "category": "Preference"
        }}
    ]
}}

Allowed categories:
Preference, Interest, Career Goal, Project, Learning

USER MESSAGE:
{user_message}
"""

    try:

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        if not response.text:
            return []

        response_text = response.text.strip()

        # Remove Markdown code fences if Gemini includes them
        response_text = re.sub(
            r"^```(?:json)?\s*|\s*```$",
            "",
            response_text,
            flags=re.IGNORECASE
        ).strip()

        data = json.loads(response_text)

        memories = data.get("memories", [])

        if not isinstance(memories, list):
            return []

        valid_memories = []

        allowed_categories = {
            "Preference",
            "Interest",
            "Career Goal",
            "Project",
            "Learning"
        }

        for memory in memories:

            if not isinstance(memory, dict):
                continue

            title = str(memory.get("title", "")).strip()
            content = str(memory.get("content", "")).strip()
            category = str(memory.get("category", "")).strip()

            if not title or not content:
                continue

            if category not in allowed_categories:
                continue

            valid_memories.append({
                "title": title,
                "content": content,
                "category": category
            })

        return valid_memories

    except Exception as error:

        print("Memory extraction failed:", error)

        return []
