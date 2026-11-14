
import streamlit as st
from datetime import datetime

from backend.vector_database import (
    sync_knowledge_base,
    semantic_search,
    collection
)

from backend.database import (
    is_knowledge_dirty,
    clear_knowledge_dirty,
    save_item,
    get_items
)

from backend.gemini_client import generate_answer

from backend.memory_extractor import extract_memory_candidates

from backend.chat_history import (
    initialize_chat_history,
    create_conversation,
    get_conversations,
    get_messages,
    save_message,
    update_conversation_title,
    delete_conversation
)


# -----------------------------------
# PROCESS QUESTION
# -----------------------------------

def process_question(question, chat_history=None):

    search_query = question

    if chat_history:
        previous_context = " ".join(
            message.get("content", "")
            for message in chat_history[-6:]
        )

        search_query = previous_context + " " + question

    results = semantic_search(
        search_query,
        top_k=5
    )

    answer = generate_answer(
        question,
        results,
        chat_history=chat_history
    )

    return answer


# -----------------------------------
# AUTOMATIC KNOWLEDGE SYNC
# -----------------------------------

def automatic_sync():

    needs_sync = (
        is_knowledge_dirty()
        or collection.count() == 0
    )

    if not needs_sync:
        return

    try:
        with st.spinner("Updating your knowledge base..."):

            total = sync_knowledge_base()

            clear_knowledge_dirty()

        st.success(
            f"Knowledge base updated! {total} records indexed."
        )

    except Exception as error:

        st.error("Automatic synchronization failed.")
        st.caption(str(error))


# -----------------------------------
# MEMORY APPROVAL
# -----------------------------------

def render_memory_approval():

    candidates = st.session_state.get(
        "pending_memory_candidates",
        []
    )

    # Show any notification carried over from an action
    notice = st.session_state.pop("memory_notice", None)

    if notice:
        notice_type, notice_message = notice

        if notice_type == "success":
            st.success(notice_message)
        elif notice_type == "warning":
            st.warning(notice_message)

    if not candidates:
        return

    st.divider()

    st.subheader("🧠 Memory Suggestions")

    st.caption(
        "MemoryOS found information that may be useful in future "
        "conversations. Review it before saving."
    )

    for index, memory in enumerate(candidates):

        title = memory.get("title", "Untitled Memory")
        content = memory.get("content", "")
        category = memory.get("category", "Preference")

        with st.container(border=True):

            st.markdown(f"**{title}**")

            st.write(content)

            st.caption(f"Category: {category}")

            col1, col2 = st.columns(2)

            with col1:

                if st.button(
                    "✅ Approve",
                    key=f"approve_memory_{index}",
                    use_container_width=True
                ):

                    existing_memories = get_items("memories")

                    normalized_content = content.strip().casefold()

                    duplicate = any(
                        item.get("content", "").strip().casefold()
                        == normalized_content
                        for item in existing_memories
                    )

                    if duplicate:

                        st.session_state.memory_notice = (
                            "warning",
                            "This memory already exists. No duplicate was saved."
                        )

                    else:

                        save_item(
                            "memories",
                            {
                                "title": title,
                                "content": content,
                                "category": category,
                                "created_at": datetime.now().isoformat()
                            }
                        )

                        st.session_state.memory_notice = (
                            "success",
                            "Memory approved and saved permanently!"
                        )

                    st.session_state.pending_memory_candidates = [
                        item
                        for i, item in enumerate(candidates)
                        if i != index
                    ]

                    st.rerun()

            with col2:

                if st.button(
                    "❌ Reject",
                    key=f"reject_memory_{index}",
                    use_container_width=True
                ):

                    st.session_state.pending_memory_candidates = [
                        item
                        for i, item in enumerate(candidates)
                        if i != index
                    ]

                    st.session_state.memory_notice = (
                        "warning",
                        "Memory suggestion rejected."
                    )

                    st.rerun()


# -----------------------------------
# ASSISTANT PAGE
# -----------------------------------

def render_assistant():

    st.title("✨ AI Assistant")

    st.write(
        "Your personal AI assistant for exploring "
        "and understanding your Second Brain."
    )

    # Initialize chat database
    initialize_chat_history()

    # Initialize session state
    if "selected_conversation_id" not in st.session_state:
        st.session_state.selected_conversation_id = None

    if "pending_memory_candidates" not in st.session_state:
        st.session_state.pending_memory_candidates = []

    if "pending_question" not in st.session_state:
        st.session_state.pending_question = None

    # --------------------------------
    # KNOWLEDGE SYNCHRONIZATION
    # --------------------------------

    automatic_sync()

    # --------------------------------
    # CONVERSATION MANAGEMENT
    # --------------------------------

    conversations = get_conversations()

    conversation_ids = [
        conversation["id"]
        for conversation in conversations
    ]

    if not conversations:

        new_id = create_conversation()

        st.session_state.selected_conversation_id = new_id

        st.rerun()

    if (
        st.session_state.selected_conversation_id
        not in conversation_ids
    ):

        st.session_state.selected_conversation_id = conversation_ids[0]

    st.subheader("💬 Your Conversations")

    col1, col2 = st.columns([3, 1])

    with col1:

        selected_id = st.selectbox(
            "Select a previous conversation",
            options=conversation_ids,
            index=conversation_ids.index(
                st.session_state.selected_conversation_id
            ),
            format_func=lambda conversation_id: next(
                (
                    conversation["title"]
                    for conversation in conversations
                    if conversation["id"] == conversation_id
                ),
                "Untitled Conversation"
            ),
            key=(
                f"conversation_selector_"
                f"{st.session_state.selected_conversation_id}"
            )
        )

        if selected_id != st.session_state.selected_conversation_id:

            st.session_state.selected_conversation_id = selected_id
            st.session_state.pending_memory_candidates = []

            st.rerun()

    with col2:

        if st.button(
            "➕ New Chat",
            use_container_width=True
        ):

            new_id = create_conversation()

            st.session_state.selected_conversation_id = new_id
            st.session_state.pending_memory_candidates = []

            st.rerun()

    # --------------------------------
    # CHAT ACTIONS
    # --------------------------------

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "🗑️ Delete Current Chat",
            use_container_width=True
        ):

            delete_conversation(
                st.session_state.selected_conversation_id
            )

            remaining = get_conversations()

            if remaining:

                st.session_state.selected_conversation_id = (
                    remaining[0]["id"]
                )

            else:

                st.session_state.selected_conversation_id = None

            st.session_state.pending_memory_candidates = []

            st.rerun()

    with col2:

        if st.button(
            "🔄 Sync Knowledge Base",
            use_container_width=True
        ):

            try:

                with st.spinner("Updating knowledge base..."):

                    total = sync_knowledge_base()

                    clear_knowledge_dirty()

                st.success(
                    f"{total} records indexed successfully!"
                )

                st.rerun()

            except Exception as error:

                st.error("Synchronization failed.")
                st.caption(str(error))

    st.caption(
        "Your conversations are saved permanently in SQLite."
    )

    st.divider()

    # --------------------------------
    # STATISTICS
    # --------------------------------

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Indexed Knowledge", collection.count())

    with col2:
        st.metric("Saved Conversations", len(get_conversations()))

    with col3:
        st.metric("AI Model", "Gemini")

    st.divider()

    # --------------------------------
    # LOAD CONVERSATION
    # --------------------------------

    conversation_id = st.session_state.selected_conversation_id

    messages = get_messages(conversation_id)

    st.subheader("Chat")

    if not messages:

        st.info(
            "Start a new conversation with your Second Brain!"
        )

        suggestions = [
            "What information do I have about Machine Learning?",
            "Show me my current projects.",
            "What tasks are still pending?",
            "Find my information about artificial intelligence."
        ]

        for index, suggestion in enumerate(suggestions):

            if st.button(
                suggestion,
                key=f"suggestion_{conversation_id}_{index}",
                use_container_width=True
            ):

                st.session_state.pending_question = suggestion

                st.rerun()

    # Display saved messages
    for message in messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # --------------------------------
    # MEMORY APPROVAL SUGGESTIONS
    # --------------------------------

    render_memory_approval()

    # --------------------------------
    # USER QUESTION
    # --------------------------------

    question = st.chat_input(
        "Ask something about your Second Brain...",
        key=f"chat_input_{conversation_id}"
    )

    pending_question = st.session_state.pop(
        "pending_question",
        None
    )

    question = question or pending_question

    # --------------------------------
    # PROCESS QUESTION
    # --------------------------------

    if question:

        previous_history = [
            {
                "role": message["role"],
                "content": message["content"]
            }
            for message in messages[-6:]
        ]

        # Save user message
        save_message(
            conversation_id,
            "user",
            question
        )

        # Set conversation title from first question
        if not messages:

            title = question[:45]

            if len(question) > 45:
                title += "..."

            update_conversation_title(
                conversation_id,
                title
            )

        # Generate Gemini response
        with st.spinner("Gemini is thinking..."):

            try:

                answer = process_question(
                    question,
                    previous_history
                )

            except Exception as error:

                answer = (
                    "Sorry, something went wrong.\n\n"
                    f"Error: {str(error)}"
                )

        # Save assistant response
        save_message(
            conversation_id,
            "assistant",
            answer
        )

        # --------------------------------
        # EXTRACT MEMORY CANDIDATES
        # --------------------------------

        try:

            with st.spinner("Checking for useful memories..."):

                candidates = extract_memory_candidates(question)

            if isinstance(candidates, list):

                st.session_state.pending_memory_candidates = candidates

            else:

                st.session_state.pending_memory_candidates = []

        except Exception as error:

            print("Memory extraction error:", error)

            st.session_state.pending_memory_candidates = []

        # Refresh chat and show memory suggestions if found
        st.rerun()
