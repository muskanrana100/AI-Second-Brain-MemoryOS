
import streamlit as st
import json

from datetime import datetime

from backend.database import (
    get_user_profile,
    save_user_profile,
    get_items,
    count_items,
    update_item,
    delete_item
)


def render_settings():

    st.title("⚙️ Settings")

    st.write(
        "Manage your profile, application preferences "
        "and personal knowledge."
    )

    # --------------------------------
    # APPLICATION PREFERENCES
    # --------------------------------

    if "user_preferences" not in st.session_state:

        st.session_state.user_preferences = {
            "username": "My Second Brain",
            "landing_page": "Home",
            "compact_mode": False,
            "notifications": True
        }

    preferences = st.session_state.user_preferences

    # --------------------------------
    # PERSONAL PROFILE
    # --------------------------------

    st.subheader("👤 Personal Profile")

    profile = get_user_profile()

    with st.form("personal_profile_form"):

        name = st.text_input(
            "Your Name",
            value=profile.get("name", "")
        )

        learning_preferences = st.text_area(
            "Learning Preferences",
            value=profile.get("learning_preferences", ""),
            placeholder="Example: Beginner-friendly explanations"
        )

        interests = st.text_area(
            "Your Interests",
            value=profile.get("interests", ""),
            placeholder="Example: AI, Machine Learning, Python"
        )

        career_goals = st.text_area(
            "Career Goals",
            value=profile.get("career_goals", ""),
            placeholder="Example: Become an AI Engineer"
        )

        response_style = st.text_input(
            "Preferred AI Response Style",
            value=profile.get("response_style", ""),
            placeholder="Example: Step-by-step with examples"
        )

        save_profile = st.form_submit_button(
            "💾 Save Personal Profile",
            use_container_width=True
        )

        if save_profile:

            updated_profile = {
                "name": name.strip(),
                "learning_preferences": learning_preferences.strip(),
                "interests": interests.strip(),
                "career_goals": career_goals.strip(),
                "response_style": response_style.strip()
            }

            save_user_profile(updated_profile)

            st.success("Personal profile saved permanently!")

            st.rerun()

    st.caption(
        "Your profile is stored in SQLite and remains "
        "available after restarting MemoryOS."
    )

    st.divider()

    # --------------------------------
    # MEMORY MANAGEMENT
    # --------------------------------

    st.subheader("🧠 Long-Term Memory Management")

    memories = get_items("memories")

    st.metric("Saved Memories", len(memories))

    if not memories:

        st.info(
            "No saved memories yet. Approve memory suggestions "
            "from the AI Assistant to build your memory bank."
        )

    else:

        memory_options = {
            f"{memory.get('title', 'Untitled')} "
            f"({memory.get('category', 'Memory')})": memory["id"]
            for memory in memories
        }

        selected_label = st.selectbox(
            "Select a memory to manage",
            options=list(memory_options.keys()),
            key="memory_manager_selector"
        )

        selected_id = memory_options[selected_label]

        selected_memory = next(
            (
                memory for memory in memories
                if memory["id"] == selected_id
            ),
            None
        )

        if selected_memory:

            with st.form("edit_memory_form"):

                edited_title = st.text_input(
                    "Memory Title",
                    value=selected_memory.get("title", "")
                )

                edited_content = st.text_area(
                    "Memory Content",
                    value=selected_memory.get("content", "")
                )

                categories = [
                    "Preference",
                    "Interest",
                    "Career Goal",
                    "Project",
                    "Learning"
                ]

                current_category = selected_memory.get(
                    "category", "Preference"
                )

                category_index = (
                    categories.index(current_category)
                    if current_category in categories
                    else 0
                )

                edited_category = st.selectbox(
                    "Category",
                    categories,
                    index=category_index
                )

                save_memory = st.form_submit_button(
                    "💾 Update Memory",
                    use_container_width=True
                )

                if save_memory:

                    if not edited_title.strip() or not edited_content.strip():

                        st.warning(
                            "Title and content cannot be empty."
                        )

                    else:

                        update_item(
                            "memories",
                            selected_id,
                            {
                                "title": edited_title.strip(),
                                "content": edited_content.strip(),
                                "category": edited_category
                            }
                        )

                        st.success("Memory updated successfully!")

                        st.rerun()

            if st.button(
                "🗑️ Delete Selected Memory",
                use_container_width=True
            ):

                delete_item("memories", selected_id)

                st.success("Memory deleted successfully!")

                st.rerun()

    st.divider()

    # --------------------------------
    # APPLICATION IDENTITY
    # --------------------------------

    st.subheader("✨ Application Identity")

    with st.form("application_profile_form"):

        username = st.text_input(
            "Application Name",
            value=preferences["username"]
        )

        save_application = st.form_submit_button(
            "Save Application Name",
            use_container_width=True
        )

        if save_application:

            if username.strip():

                preferences["username"] = username.strip()

                st.success("Application name updated!")

            else:

                st.warning("Application name cannot be empty.")

    st.divider()

    # --------------------------------
    # APPLICATION PREFERENCES
    # --------------------------------

    st.subheader("🎨 Application Preferences")

    pages = [
        "Home",
        "Notes",
        "Knowledge Graph",
        "Tasks",
        "Projects",
        "Assets",
        "AI Assistant",
        "Settings"
    ]

    with st.form("preferences_form"):

        landing_page = st.selectbox(
            "Default Landing Page",
            pages,
            index=pages.index(preferences["landing_page"])
        )

        compact_mode = st.checkbox(
            "Compact Mode",
            value=preferences["compact_mode"]
        )

        notifications = st.checkbox(
            "Enable Notifications",
            value=preferences["notifications"]
        )

        save_preferences = st.form_submit_button(
            "Save Preferences",
            use_container_width=True
        )

        if save_preferences:

            preferences["landing_page"] = landing_page
            preferences["compact_mode"] = compact_mode
            preferences["notifications"] = notifications

            st.success("Preferences saved successfully!")

    st.caption(
        "Application preferences are currently session-based."
    )

    st.divider()

    # --------------------------------
    # KNOWLEDGE STATISTICS
    # --------------------------------

    st.subheader("📊 Knowledge Statistics")

    memories = get_items("memories")
    notes = get_items("notes")
    tasks = get_items("tasks")
    projects = get_items("projects")
    assets = get_items("assets")

    total_items = (
        len(memories)
        + len(notes)
        + len(tasks)
        + len(projects)
        + len(assets)
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Memories", count_items("memories"))

    with col2:
        st.metric("Notes", count_items("notes"))

    with col3:
        st.metric("Tasks", count_items("tasks"))

    col4, col5, col6 = st.columns(3)

    with col4:
        st.metric("Projects", count_items("projects"))

    with col5:
        st.metric("Assets", count_items("assets"))

    with col6:
        st.metric("Total Items", total_items)

    st.divider()

    # --------------------------------
    # EXPORT KNOWLEDGE
    # --------------------------------

    st.subheader("📦 Export Your Knowledge")

    export_data = {
        "application": preferences["username"],
        "profile": get_user_profile(),
        "exported_at": datetime.now().isoformat(),
        "memories": memories,
        "notes": notes,
        "tasks": tasks,
        "projects": projects,
        "assets": assets
    }

    json_data = json.dumps(
        export_data,
        indent=4,
        default=str
    )

    st.download_button(
        label="⬇️ Export Knowledge as JSON",
        data=json_data,
        file_name="memoryos_backup.json",
        mime="application/json",
        use_container_width=True
    )

    st.divider()

    # --------------------------------
    # CHAT MANAGEMENT
    # --------------------------------

    st.subheader("💬 Chat Management")

    st.info(
        "Your conversations are stored permanently. "
        "Use the AI Assistant page to manage individual chats."
    )

    st.divider()

    # --------------------------------
    # APPLICATION INFORMATION
    # --------------------------------

    st.subheader("ℹ️ About MemoryOS")

    st.markdown(
        """
        **MemoryOS – Your Personal AI Second Brain**

        - Version: 1.0
        - Interface: Streamlit
        - Storage: SQLite + ChromaDB
        - AI Integration: Google Gemini
        - Memory Extraction: Gemini
        - Theme: Premium Futuristic Purple
        """
    )

    st.caption(
        "Your personal knowledge workspace, "
        "designed to organize and connect your digital life."
    )
