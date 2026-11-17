import streamlit as st
import json
from datetime import datetime

from backend.database import (
    initialize_database,
    get_items,
    save_item,
    update_item,
    delete_item,
    count_items,
    get_user_profile,
    save_user_profile
)


# =========================================================
# PERSONAL PROFILE
# =========================================================

def render_personal_profile():

    st.subheader("Personal Profile")

    profile = get_user_profile()

    with st.form("personal_profile_form"):

        name = st.text_input(
            "Your Name",
            value=profile.get("name", "")
        )

        learning_preferences = st.text_area(
            "Learning Preferences",
            value=profile.get("learning_preferences", ""),
            placeholder="Example: I prefer beginner-friendly explanations."
        )

        interests = st.text_area(
            "Interests",
            value=profile.get("interests", "")
        )

        career_goals = st.text_area(
            "Career Goals",
            value=profile.get("career_goals", "")
        )

        response_style = st.text_area(
            "Preferred Response Style",
            value=profile.get("response_style", ""),
            placeholder="Example: Detailed explanations with practical examples."
        )

        submitted = st.form_submit_button(
            "Save Profile",
            use_container_width=True
        )

        if submitted:

            updated_profile = {
                "name": name.strip(),
                "learning_preferences": learning_preferences.strip(),
                "interests": interests.strip(),
                "career_goals": career_goals.strip(),
                "response_style": response_style.strip()
            }

            try:
                save_user_profile(updated_profile)

                st.session_state["profile_save_notice"] = (
                    "Your profile was saved successfully!"
                )

                st.rerun()

            except Exception as error:
                st.error(f"Could not save profile: {error}")

    if st.session_state.get("profile_save_notice"):

        st.success(
            st.session_state.pop("profile_save_notice")
        )


# =========================================================
# LONG-TERM MEMORY MANAGEMENT
# =========================================================

def render_memory_management():

    st.subheader("Long-Term Memory Management")

    memories = get_items("memories") or []

    st.write(
        "These are the memories that MemoryOS has saved "
        "to personalize your AI experience."
    )

    st.metric("Total Saved Memories", len(memories))

    if not memories:

        st.info("No saved memories yet.")

        return

    st.divider()

    # Display all saved memories
    # (containers are used here instead of expanders,
    # because this section already sits inside an expander)
    for index, memory in enumerate(memories, start=1):

        with st.container(border=True):

            st.markdown(
                f"**{index}. {memory.get('title', 'Untitled Memory')}**"
            )

            st.write(
                memory.get("content", "")
            )

            st.caption(
                f"Category: {memory.get('category', 'General')}"
            )

            if memory.get("created_at"):
                st.caption(
                    f"Created: {memory.get('created_at')}"
                )

    st.divider()

    st.markdown("### Edit or Delete a Memory")

    # Select memory using its unique ID
    memory_options = {}

    for memory in memories:

        memory_id = memory.get("id")

        if memory_id:

            label = (
                f"{memory.get('title', 'Untitled')} "
                f"({str(memory_id)[:8]})"
            )

            memory_options[label] = memory

    if not memory_options:

        st.warning("No editable memory IDs were found.")

        return

    selected_label = st.selectbox(
        "Select a Memory",
        list(memory_options.keys()),
        key="selected_memory_label"
    )

    selected_memory = memory_options[selected_label]

    selected_id = selected_memory.get("id")

    # -----------------------------------------------------
    # EDIT MEMORY
    # -----------------------------------------------------

    st.markdown("#### Edit Selected Memory")

    with st.form("edit_memory_form"):

        updated_title = st.text_input(
            "Memory Title",
            value=selected_memory.get("title", "")
        )

        updated_content = st.text_area(
            "Memory Content",
            value=selected_memory.get("content", ""),
            height=120
        )

        categories = [
            "Preference",
            "Interest",
            "Career Goal",
            "Project",
            "Learning",
            "General"
        ]

        current_category = selected_memory.get(
            "category",
            "General"
        )

        if current_category not in categories:
            categories.append(current_category)

        category_index = categories.index(current_category)

        updated_category = st.selectbox(
            "Category",
            categories,
            index=category_index
        )

        update_button = st.form_submit_button(
            "Update Memory",
            use_container_width=True
        )

        if update_button:

            if not updated_title.strip():
                st.error("Memory title cannot be empty.")

            elif not updated_content.strip():
                st.error("Memory content cannot be empty.")

            else:

                updated_data = {
                    "title": updated_title.strip(),
                    "content": updated_content.strip(),
                    "category": updated_category,
                    "updated_at": datetime.now().isoformat()
                }

                try:

                    success = update_item(
                        "memories",
                        selected_id,
                        updated_data
                    )

                    if success:

                        # Verify that the updated data
                        # actually exists in SQLite.
                        saved_memories = get_items("memories") or []

                        saved_memory = next(
                            (
                                memory for memory in saved_memories
                                if memory.get("id") == selected_id
                            ),
                            None
                        )

                        if (
                            saved_memory
                            and saved_memory.get("title") == updated_title.strip()
                            and saved_memory.get("content") == updated_content.strip()
                            and saved_memory.get("category") == updated_category
                        ):

                            st.session_state["memory_update_notice"] = (
                                "Memory updated and verified successfully!"
                            )

                            st.rerun()

                        else:
                            st.error(
                                "Update was attempted, but verification failed."
                            )

                    else:
                        st.error(
                            "Memory could not be updated in the database."
                        )

                except Exception as error:

                    st.error(
                        f"Error while updating memory: {error}"
                    )

    if st.session_state.get("memory_update_notice"):

        st.success(
            st.session_state.pop("memory_update_notice")
        )

    st.divider()

    # -----------------------------------------------------
    # DELETE MEMORY
    # -----------------------------------------------------

    st.markdown("#### Delete Selected Memory")

    st.warning(
        "Deleting a memory is permanent. "
        "Make sure you want to remove it."
    )

    confirm_delete = st.checkbox(
        "I confirm that I want to delete this memory.",
        key=f"confirm_delete_memory_{selected_id}"
    )

    if st.button(
        "Delete Memory",
        disabled=not confirm_delete,
        use_container_width=True
    ):

        try:

            success = delete_item(
                "memories",
                selected_id
            )

            if success:

                st.session_state["memory_delete_notice"] = (
                    "Memory deleted successfully!"
                )

                st.rerun()

            else:

                st.error(
                    "Memory could not be deleted."
                )

        except Exception as error:

            st.error(
                f"Error while deleting memory: {error}"
            )

    if st.session_state.get("memory_delete_notice"):

        st.success(
            st.session_state.pop("memory_delete_notice")
        )


# =========================================================
# KNOWLEDGE STATISTICS
# =========================================================

def render_knowledge_statistics():

    st.subheader("Knowledge Statistics")

    record_types = [
        "memories",
        "notes",
        "tasks",
        "projects"
    ]

    columns = st.columns(4)

    for column, record_type in zip(columns, record_types):

        try:
            count = count_items(record_type)
        except Exception:
            count = len(get_items(record_type) or [])

        with column:

            st.metric(
                record_type.capitalize(),
                count
            )


# =========================================================
# EXPORT KNOWLEDGE
# =========================================================

def render_export_section():

    st.subheader("Export Your Knowledge")

    st.write(
        "Download your saved MemoryOS knowledge "
        "as a JSON file."
    )

    export_data = {}

    record_types = [
        "memories",
        "notes",
        "tasks",
        "projects"
    ]

    for record_type in record_types:

        export_data[record_type] = (
            get_items(record_type) or []
        )

    export_data["profile"] = get_user_profile()

    export_data["exported_at"] = datetime.now().isoformat()

    json_data = json.dumps(
        export_data,
        indent=4,
        ensure_ascii=False
    )

    st.download_button(
        label="Download Knowledge Backup",
        data=json_data,
        file_name="memoryos_backup.json",
        mime="application/json",
        use_container_width=True
    )


# =========================================================
# APPLICATION PREFERENCES
# =========================================================

def render_application_preferences():

    st.subheader("Application Preferences")

    st.write(
        "These preferences control the current application session."
    )

    st.checkbox(
        "Enable notifications",
        value=st.session_state.get(
            "notifications_enabled",
            True
        ),
        key="notifications_enabled"
    )

    st.checkbox(
        "Show task insights",
        value=st.session_state.get(
            "task_insights_enabled",
            True
        ),
        key="task_insights_enabled"
    )

    st.checkbox(
        "Enable AI suggestions",
        value=st.session_state.get(
            "ai_suggestions_enabled",
            True
        ),
        key="ai_suggestions_enabled"
    )


# =========================================================
# ABOUT MEMORYOS
# =========================================================

def render_about():

    st.subheader("About MemoryOS")

    st.markdown(
        """
        **MemoryOS – Your AI Second Brain**

        MemoryOS is designed to help you:

        - Store and organize personal knowledge.
        - Manage notes, tasks and projects.
        - Build connections between information.
        - Search knowledge using semantic search.
        - Interact with an AI assistant.
        - Save useful long-term memories.
        - Personalize AI responses using your profile.
        """
    )

    st.caption("MemoryOS | AI Second Brain")


# =========================================================
# MAIN SETTINGS PAGE
# =========================================================

def render_settings():

    initialize_database()

    st.title("Settings")

    st.caption(
        "Manage your profile, memories, application "
        "preferences and knowledge."
    )

    st.divider()

    # Personal profile
    with st.expander(
        "Personal Profile",
        expanded=True
    ):

        render_personal_profile()

    st.divider()

    # Memory management
    with st.expander(
        "Long-Term Memory Management",
        expanded=True
    ):

        render_memory_management()

    st.divider()

    # Statistics
    with st.expander(
        "Knowledge Statistics"
    ):

        render_knowledge_statistics()

    st.divider()

    # Export
    with st.expander(
        "Export Knowledge"
    ):

        render_export_section()

    st.divider()

    # Preferences
    with st.expander(
        "Application Preferences"
    ):

        render_application_preferences()

    st.divider()

    # About
    with st.expander(
        "About MemoryOS"
    ):

        render_about()