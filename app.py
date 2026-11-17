
import streamlit as st
from pathlib import Path
from datetime import datetime
import uuid

from backend.database import (
    initialize_database,
    save_item,
    get_items,
    update_item,
    delete_item,
    count_items
)

from page_modules.notes import render_notes
from page_modules.tasks import render_tasks
from page_modules.projects import render_projects
from page_modules.assets import render_assets
from page_modules.knowledge_graph import render_knowledge_graph
from page_modules.assistant import render_assistant
from page_modules.settings import render_settings


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Second Brain",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# LOAD CUSTOM CSS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
css_path = BASE_DIR / "assets" / "style.css"

if css_path.exists():
    with open(css_path, "r", encoding="utf-8") as file:
        st.html(f"<style>{file.read()}</style>")
else:
    st.warning("CSS file not found: assets/style.css")


# ==========================================
# DATABASE + SESSION STATE
# ==========================================

initialize_database()

if "navigation" not in st.session_state:
    st.session_state.navigation = "Home"

if "memories" not in st.session_state:
    st.session_state.memories = get_items("memories")


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

pages = [
    ("⌂", "Home"),
    ("✎", "Notes"),
    ("◎", "Knowledge Graph"),
    ("✓", "Tasks"),
    ("▦", "Projects"),
    ("▧", "Assets"),
    ("✦", "AI Assistant"),
    ("⚙", "Settings")
]

with st.sidebar:

    # BRAND

    st.html("""
    <div class="sidebar-brand">
        <div class="brand-title">✦ SECOND BRAIN</div>
        <div class="brand-subtitle">
            YOUR PERSONAL KNOWLEDGE SPACE
        </div>
    </div>
    """)

    st.divider()

    # SIDEBAR LABEL

    st.html("""
    <div class="sidebar-label">WORKSPACE</div>
    """)

    # NAVIGATION BUTTONS

    for icon, page in pages:

        is_active = (
            st.session_state.navigation == page
        )

        if st.button(
            f"{icon}   {page}",
            key=f"nav_{page}",
            use_container_width=True,
            type="primary" if is_active else "secondary"
        ):

            st.session_state.navigation = page
            st.rerun()

    st.divider()

    # SIDEBAR FOOTER

    st.html("""
    <div class="sidebar-footer">

        <div class="footer-title">
            ✦ LOCAL-FIRST KNOWLEDGE OS
        </div>

        <div class="footer-description">
            Your knowledge. Organized. Connected.
        </div>

        <div class="footer-status">
            ● SYSTEM ONLINE
        </div>

    </div>
    """)


selected_page = st.session_state.navigation


# ==========================================
# HOME DASHBOARD
# ==========================================

if selected_page == "Home":

    # --------------------------------------
    # LOAD LIVE DATABASE DATA
    # --------------------------------------

    st.session_state.memories = get_items("memories")

    memories = st.session_state.memories

    memory_count = count_items("memories")
    document_count = count_items("assets")
    project_count = count_items("projects")

    total_core_items = (
        memory_count +
        document_count +
        project_count
    )

    # --------------------------------------
    # PREMIUM WELCOME HEADER
    # --------------------------------------

    st.html("""
    <div class="home-hero">

        <div class="hero-eyebrow">
            ✦ YOUR PERSONAL KNOWLEDGE OS
        </div>

        <h1>
            Good to see you.
            <span class="hero-sparkle">✦</span>
        </h1>

        <p>
            Your ideas, knowledge and projects —
            all in one intelligent space.
        </p>

        <div class="hero-status">
            <span class="status-dot"></span>
            YOUR SECOND BRAIN IS READY
        </div>

    </div>
    """)

    st.write("")

    # --------------------------------------
    # DASHBOARD METRICS
    # --------------------------------------

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="✦ Memories",
            value=memory_count
        )

    with col2:
        st.metric(
            label="▧ Documents",
            value=document_count
        )

    with col3:
        st.metric(
            label="▦ Projects",
            value=project_count
        )

    with col4:
        st.metric(
            label="◎ Core Items",
            value=total_core_items
        )

    st.write("")
    st.divider()

    # --------------------------------------
    # QUICK CAPTURE
    # --------------------------------------

    st.markdown("### ✦ Quick Capture")

    st.caption(
        "Save an idea, thought or important detail before you forget it."
    )

    with st.container(border=True):

        with st.form(
            "quick_capture_form",
            clear_on_submit=True
        ):

            captured_note = st.text_area(
                "Capture your thoughts",
                placeholder=(
                    "Write anything you want your "
                    "Second Brain to remember..."
                ),
                height=115
            )

            submitted = st.form_submit_button(
                "✦ Capture Memory",
                use_container_width=False
            )

        if submitted:

            if captured_note.strip():

                new_memory = {
                    "id": str(uuid.uuid4()),
                    "title": captured_note.strip()[:60],
                    "content": captured_note.strip(),
                    "created_at": datetime.now().isoformat()
                }

                save_item("memories", new_memory)

                st.session_state.memories = get_items("memories")

                st.success(
                    "Memory captured successfully! 💜"
                )

                st.rerun()

            else:

                st.warning(
                    "Please enter something first."
                )

    st.write("")

    # --------------------------------------
    # KNOWLEDGE SPACE + AI ASSISTANT
    # --------------------------------------

    left, right = st.columns([1.4, 1])

    # --------------------------------------
    # KNOWLEDGE SPACE
    # --------------------------------------

    with left:

        st.markdown("### ✦ Your Knowledge Space")

        with st.container(border=True):

            st.html(f"""
            <div class="knowledge-space">

                <div class="knowledge-orbit">◎</div>

                <div class="knowledge-heading">
                    Your knowledge universe
                </div>

                <p>
                    Every memory, note, task and project
                    contributes to your growing knowledge space.
                </p>

                <div class="knowledge-stats">

                    <div>
                        <strong>{memory_count}</strong>
                        <span>Memories</span>
                    </div>

                    <div>
                        <strong>{document_count}</strong>
                        <span>Documents</span>
                    </div>

                    <div>
                        <strong>{project_count}</strong>
                        <span>Projects</span>
                    </div>

                </div>

                <div class="knowledge-decoration">
                    ✧ ───────── ◎ ───────── ✧
                </div>

            </div>
            """)

            if st.button(
                "Explore Knowledge Graph  →",
                key="home_open_graph",
                use_container_width=True
            ):

                st.session_state.navigation = "Knowledge Graph"
                st.rerun()

    # --------------------------------------
    # AI ASSISTANT
    # --------------------------------------

    with right:

        st.markdown("### ✦ AI Assistant")

        with st.container(border=True):

            st.html("""
            <div class="assistant-card">

                <div class="assistant-icon">✦</div>

                <div class="assistant-heading">
                    Meet your AI companion
                </div>

                <p>
                    Ask questions, explore ideas and
                    discover useful information from
                    your personal knowledge.
                </p>

                <div class="assistant-status">
                    <span class="status-dot"></span>
                    READY TO ASSIST
                </div>

            </div>
            """)

            if st.button(
                "Open AI Assistant  →",
                key="home_open_assistant",
                use_container_width=True
            ):

                st.session_state.navigation = "AI Assistant"
                st.rerun()

    # --------------------------------------
    # RECENT MEMORIES
    # --------------------------------------

    st.write("")
    st.divider()

    st.markdown("### ✦ Recently Captured Memories")

    st.caption(
        "Your latest thoughts, safely stored in your Second Brain."
    )

    # LOAD LATEST MEMORIES

    st.session_state.memories = get_items("memories")

    if st.session_state.memories:

        recent_memories = list(
            reversed(st.session_state.memories[-5:])
        )

        for index, memory in enumerate(recent_memories):

            memory_id = memory["id"]

            with st.container(border=True):

                memory_col, action_col = st.columns([5, 1])

                with memory_col:

                    st.caption(
                        f"✦ MEMORY {len(st.session_state.memories) - index}"
                    )

                    st.write(
                        memory.get("content", "")
                    )

                    created_at = memory.get("created_at")

                    if created_at:

                        st.caption(
                            f"Saved: {created_at[:16].replace('T', ' ')}"
                        )

                with action_col:

                    st.write("")

                    with st.popover("•••"):

                        # EDIT MEMORY

                        with st.form(
                            key=f"edit_memory_{memory_id}"
                        ):

                            edited_content = st.text_area(
                                "Edit your memory",
                                value=memory.get("content", ""),
                                height=120
                            )

                            save_memory = st.form_submit_button(
                                "Save Changes",
                                use_container_width=True
                            )

                        if save_memory:

                            if edited_content.strip():

                                update_item(
                                    "memories",
                                    memory_id,
                                    {
                                        "title": edited_content.strip()[:60],
                                        "content": edited_content.strip()
                                    }
                                )

                                st.success(
                                    "Memory updated successfully!"
                                )

                                st.rerun()

                            else:

                                st.warning(
                                    "Memory cannot be empty."
                                )

                        st.divider()

                        # DELETE MEMORY

                        if st.button(
                            "🗑 Delete Memory",
                            key=f"delete_memory_{memory_id}",
                            use_container_width=True
                        ):

                            delete_item(
                                "memories",
                                memory_id
                            )

                            st.session_state.memories = get_items(
                                "memories"
                            )

                            st.success(
                                "Memory deleted successfully!"
                            )

                            st.rerun()

    else:

        st.info(
            "Your captured memories will appear here. "
            "Use Quick Capture to save your first thought."
        )


# ==========================================
# NOTES PAGE
# ==========================================

elif selected_page == "Notes":

    render_notes()


# ==========================================
# KNOWLEDGE GRAPH PAGE
# ==========================================

elif selected_page == "Knowledge Graph":

    render_knowledge_graph()


# ==========================================
# TASKS PAGE
# ==========================================

elif selected_page == "Tasks":

    st.title("✓ Tasks")

    render_tasks()


# ==========================================
# PROJECTS PAGE
# ==========================================

elif selected_page == "Projects":

    render_projects()


# ==========================================
# ASSETS PAGE
# ==========================================

elif selected_page == "Assets":

    render_assets()


# ==========================================
# AI ASSISTANT PAGE
# ==========================================

elif selected_page == "AI Assistant":

    render_assistant()


# ==========================================
# SETTINGS PAGE
# ==========================================

elif selected_page == "Settings":

    render_settings()
