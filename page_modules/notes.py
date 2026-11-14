
import streamlit as st
import uuid

from datetime import datetime

from backend.database import (
    initialize_database,
    save_item,
    get_items,
    update_item,
    delete_item
)


def render_notes():

    # -----------------------------------
    # PAGE HEADER
    # -----------------------------------

    st.title("📝 Notes Management")

    st.write(
        "Create, organize, search and permanently save your notes."
    )

    # -----------------------------------
    # DATABASE INITIALIZATION
    # -----------------------------------

    initialize_database()

    # Load notes directly from SQLite
    notes = get_items("notes")

    categories = [
        "Personal",
        "Study",
        "Work",
        "Ideas",
        "Research",
        "Other"
    ]

    # -----------------------------------
    # CREATE NEW NOTE
    # -----------------------------------

    st.subheader("➕ Create New Note")

    with st.form("create_note_form", clear_on_submit=True):

        title = st.text_input(
            "Note Title",
            placeholder="Enter your note title..."
        )

        category = st.selectbox(
            "Category",
            categories
        )

        content = st.text_area(
            "Note Content",
            placeholder="Write your thoughts here...",
            height=150
        )

        submit = st.form_submit_button(
            "Save Note",
            use_container_width=True
        )

        if submit:

            if not title.strip() or not content.strip():

                st.warning(
                    "Please enter both title and content."
                )

            else:

                note = {
                    "id": str(uuid.uuid4()),
                    "title": title.strip(),
                    "category": category,
                    "content": content.strip(),
                    "created_at": datetime.now().isoformat()
                }

                save_item("notes", note)

                st.success("Note saved successfully!")

                st.rerun()

    st.divider()

    # -----------------------------------
    # NOTE STATISTICS
    # -----------------------------------

    notes = get_items("notes")

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Total Notes",
            len(notes)
        )

    with col2:

        total_categories = len(
            set(note.get("category", "Other") for note in notes)
        )

        st.metric(
            "Categories",
            total_categories
        )

    st.divider()

    # -----------------------------------
    # SEARCH AND FILTER
    # -----------------------------------

    st.subheader("📚 Your Notes")

    search = st.text_input(
        "🔍 Search Notes",
        placeholder="Search by title or content..."
    )

    selected_category = st.selectbox(
        "Filter by Category",
        ["All"] + categories
    )

    filtered_notes = []

    for note in notes:

        note_title = note.get("title", "")
        note_content = note.get("content", "")
        note_category = note.get("category", "Other")

        matches_search = (
            search.lower() in note_title.lower()
            or search.lower() in note_content.lower()
        )

        matches_category = (
            selected_category == "All"
            or selected_category == note_category
        )

        if matches_search and matches_category:

            filtered_notes.append(note)

    # -----------------------------------
    # DISPLAY NOTES
    # -----------------------------------

    if not filtered_notes:

        st.info(
            "No notes found. Create your first note!"
        )

    else:

        for note in filtered_notes:

            note_id = note["id"]

            with st.container(border=True):

                # NOTE INFORMATION

                st.markdown(
                    f"### 📝 {note['title']}"
                )

                st.caption(
                    f"Category: {note.get('category', 'Other')}"
                )

                st.write(
                    note.get("content", "")
                )

                if note.get("created_at"):

                    st.caption(
                        f"Created: {note['created_at']}"
                    )

                st.divider()

                # -----------------------------------
                # EDIT NOTE
                # -----------------------------------

                with st.expander("✏️ Edit Note"):

                    with st.form(
                        key=f"edit_form_{note_id}"
                    ):

                        edited_title = st.text_input(
                            "Note Title",
                            value=note.get("title", ""),
                            key=f"title_{note_id}"
                        )

                        current_category = note.get(
                            "category", "Other"
                        )

                        category_index = (
                            categories.index(current_category)
                            if current_category in categories
                            else categories.index("Other")
                        )

                        edited_category = st.selectbox(
                            "Category",
                            categories,
                            index=category_index,
                            key=f"category_{note_id}"
                        )

                        edited_content = st.text_area(
                            "Note Content",
                            value=note.get("content", ""),
                            height=150,
                            key=f"content_{note_id}"
                        )

                        update_button = st.form_submit_button(
                            "💾 Update Note",
                            use_container_width=True
                        )

                        if update_button:

                            if (
                                not edited_title.strip()
                                or not edited_content.strip()
                            ):

                                st.warning(
                                    "Title and content cannot be empty."
                                )

                            else:

                                updated_data = {
                                    "title": edited_title.strip(),
                                    "category": edited_category,
                                    "content": edited_content.strip()
                                }

                                success = update_item(
                                    "notes",
                                    note_id,
                                    updated_data
                                )

                                if success:

                                    st.success(
                                        "Note updated successfully!"
                                    )

                                else:

                                    st.error(
                                        "Could not update this note."
                                    )

                                st.rerun()

                # -----------------------------------
                # DELETE NOTE
                # -----------------------------------

                if st.button(
                    "🗑️ Delete Note",
                    key=f"delete_note_{note_id}",
                    use_container_width=True
                ):

                    delete_item("notes", note_id)

                    st.success(
                        "Note deleted successfully!"
                    )

                    st.rerun()
