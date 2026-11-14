
import streamlit as st
import uuid
from pathlib import Path
from datetime import datetime

from backend.database import (
    initialize_database,
    save_item,
    get_items,
    update_item,
    delete_item
)

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

CATEGORIES = [
    "Study",
    "Work",
    "Projects",
    "Research",
    "Personal",
    "Other"
]


def render_assets():

    initialize_database()

    # Initialize uploader version
    if "asset_uploader_version" not in st.session_state:
        st.session_state.asset_uploader_version = 0

    # Display messages after automatic refresh
    if "asset_notice" in st.session_state:
        st.success(st.session_state.asset_notice)
        del st.session_state.asset_notice

    st.title("📁 Assets Management")
    st.write("Upload, organize, search and manage your important files.")

    # ---------------- UPLOAD SECTION ----------------

    st.subheader("Upload New Asset")

    uploaded_file = st.file_uploader(
        "Choose a file",
        type=[
            "pdf", "docx", "doc", "txt",
            "png", "jpg", "jpeg", "webp",
            "csv", "xlsx", "pptx"
        ],
        key=f"asset_uploader_{st.session_state.asset_uploader_version}"
    )

    category = st.selectbox(
        "Select Category",
        CATEGORIES
    )

    if st.button("Upload Asset", use_container_width=True):

        if uploaded_file is None:
            st.warning("Please select a file first.")

        else:
            asset_id = str(uuid.uuid4())

            original_name = Path(uploaded_file.name).name
            extension = Path(original_name).suffix.lower()

            safe_name = f"{asset_id}{extension}"
            file_path = UPLOAD_DIR / safe_name

            try:
                with open(file_path, "wb") as file:
                    file.write(uploaded_file.getbuffer())

                asset = {
                    "id": asset_id,
                    "name": original_name,
                    "stored_name": safe_name,
                    "category": category,
                    "size": len(uploaded_file.getbuffer()),
                    "uploaded_at": datetime.now().strftime(
                        "%d %b %Y, %I:%M %p"
                    )
                }

                save_item("assets", asset)

                # Show success message after refresh
                st.session_state.asset_notice = (
                    "Asset uploaded successfully!"
                )

                # Change uploader key to clear selected file
                st.session_state.asset_uploader_version += 1

                st.rerun()

            except Exception as error:

                if file_path.is_file():
                    file_path.unlink()

                st.error(f"Upload failed: {error}")

    st.divider()

    # ---------------- LOAD ASSETS ----------------

    assets = get_items("assets")

    # ---------------- ASSET STATISTICS ----------------

    col1, col2, col3 = st.columns(3)

    total_size = sum(asset["size"] for asset in assets)

    with col1:
        st.metric("Total Assets", len(assets))

    with col2:
        st.metric(
            "Total Storage",
            f"{total_size / (1024 * 1024):.2f} MB"
        )

    with col3:
        st.metric(
            "Categories",
            len(set(asset["category"] for asset in assets))
        )

    st.divider()

    # ---------------- SEARCH AND FILTER ----------------

    st.subheader("Your Assets")

    search_query = st.text_input(
        "🔍 Search Assets",
        placeholder="Search by file name..."
    )

    selected_category = st.selectbox(
        "Filter by Category",
        [
            "All",
            *CATEGORIES
        ]
    )

    filtered_assets = []

    for asset in assets:

        matches_search = (
            search_query.lower() in asset["name"].lower()
        )

        matches_category = (
            selected_category == "All"
            or asset["category"] == selected_category
        )

        if matches_search and matches_category:
            filtered_assets.append(asset)

    # ---------------- DISPLAY ASSETS ----------------

    if not filtered_assets:

        st.info("No assets found. Upload your first file!")

    else:

        for asset in filtered_assets:

            with st.container(border=True):

                col1, col2 = st.columns([4, 1])

                with col1:

                    st.markdown(f"**📄 {asset['name']}**")

                    st.caption(
                        f"Category: {asset['category']} | "
                        f"Size: {asset['size'] / 1024:.2f} KB"
                    )

                    st.caption(
                        f"Uploaded: {asset['uploaded_at']}"
                    )

                with col2:

                    stored_name = Path(
                        asset["stored_name"]
                    ).name

                    file_path = UPLOAD_DIR / stored_name

                    if file_path.is_file():

                        with open(file_path, "rb") as file:

                            st.download_button(
                                "⬇️ Download",
                                data=file.read(),
                                file_name=asset["name"],
                                key=f"download_{asset['id']}",
                                use_container_width=True
                            )

                    else:
                        st.warning("File is missing.")

                    if st.button(
                        "🗑️ Delete",
                        key=f"delete_{asset['id']}",
                        use_container_width=True
                    ):

                        if file_path.is_file():
                            file_path.unlink()

                        delete_item("assets", asset["id"])

                        st.session_state.asset_notice = (
                            "Asset deleted successfully!"
                        )

                        st.rerun()

                # ---------------- EDIT ASSET ----------------

                with st.expander("✏️ Edit Asset"):

                    with st.form(
                        key=f"edit_asset_form_{asset['id']}"
                    ):

                        edited_name = st.text_input(
                            "File Name",
                            value=asset["name"]
                        )

                        edited_category = st.selectbox(
                            "Category",
                            CATEGORIES,
                            index=CATEGORIES.index(
                                asset["category"]
                            ),
                            key=f"edit_category_{asset['id']}"
                        )

                        update_button = st.form_submit_button(
                            "Save Changes",
                            use_container_width=True
                        )

                    if update_button:

                        edited_name = Path(
                            edited_name.strip()
                        ).name

                        if not edited_name:
                            st.warning(
                                "File name cannot be empty."
                            )

                        else:

                            update_item(
                                "assets",
                                asset["id"],
                                {
                                    "name": edited_name,
                                    "category": edited_category
                                }
                            )

                            st.session_state.asset_notice = (
                                "Asset updated successfully!"
                            )

                            st.rerun()
