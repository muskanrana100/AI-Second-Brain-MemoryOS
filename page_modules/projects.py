
import streamlit as st
from datetime import datetime, date
import uuid

from backend.database import (
    initialize_database,
    save_item,
    get_items,
    update_item,
    delete_item
)


def render_projects():

    initialize_database()

    st.title("▦ My Projects")
    st.caption("Organize your goals, track progress and manage your work.")

    st.divider()

    # LOAD PROJECTS FROM SQLITE
    projects = get_items("projects")

    # PROJECT STATISTICS

    total = len(projects)

    completed = sum(
        project.get("status") == "Completed"
        for project in projects
    )

    active = sum(
        project.get("status") == "In Progress"
        for project in projects
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Projects", total)

    with col2:
        st.metric("Active Projects", active)

    with col3:
        st.metric("Completed Projects", completed)

    st.divider()

    # CREATE PROJECT

    st.markdown("### ✦ Create New Project")

    with st.container(border=True):

        with st.form("create_project_form", clear_on_submit=True):

            title = st.text_input(
                "Project Name",
                placeholder="Enter your project name..."
            )

            description = st.text_area(
                "Project Description",
                placeholder="Describe your project..."
            )

            col1, col2 = st.columns(2)

            with col1:
                category = st.selectbox(
                    "Category",
                    [
                        "AI / Machine Learning",
                        "Development",
                        "Research",
                        "Personal",
                        "Academic",
                        "Other"
                    ]
                )

            with col2:
                deadline = st.date_input(
                    "Target Completion Date",
                    value=date.today()
                )

            submitted = st.form_submit_button(
                "✦ Create Project",
                use_container_width=True
            )

        if submitted:

            if title.strip():

                new_project = {
                    "id": str(uuid.uuid4()),
                    "title": title.strip(),
                    "description": description.strip(),
                    "category": category,
                    "deadline": deadline.isoformat(),
                    "status": "Not Started",
                    "progress": 0,
                    "created_at": datetime.now().isoformat()
                }

                save_item("projects", new_project)

                st.success("Project created successfully! 💜")
                st.rerun()

            else:
                st.warning("Please enter a project name.")

    st.divider()

    # PROJECT FILTERS

    st.markdown("### ✦ Your Projects")

    col1, col2 = st.columns(2)

    with col1:
        status_filter = st.selectbox(
            "Filter by Status",
            ["All", "Not Started", "In Progress", "Completed"]
        )

    with col2:
        category_filter = st.selectbox(
            "Filter by Category",
            [
                "All",
                "AI / Machine Learning",
                "Development",
                "Research",
                "Personal",
                "Academic",
                "Other"
            ]
        )

    filtered_projects = []

    for project in projects:

        if (
            status_filter != "All"
            and project.get("status") != status_filter
        ):
            continue

        if (
            category_filter != "All"
            and project.get("category") != category_filter
        ):
            continue

        filtered_projects.append(project)

    st.caption(f"{len(filtered_projects)} projects found")

    # DISPLAY PROJECTS

    if not filtered_projects:

        st.info("No projects found. Create your first project!")

    else:

        for project in filtered_projects:

            project_id = project["id"]

            with st.container(border=True):

                col1, col2 = st.columns([4, 1])

                with col1:

                    st.markdown(f"### {project['title']}")

                    st.caption(
                        f"✦ {project.get('category', 'Other')} | "
                        f"{project.get('status', 'Not Started')}"
                    )

                with col2:

                    if st.button(
                        "🗑 Delete",
                        key=f"delete_project_{project_id}"
                    ):

                        delete_item("projects", project_id)

                        st.success("Project deleted successfully!")
                        st.rerun()

                st.write(project.get("description", ""))

                progress = int(project.get("progress", 0))

                st.markdown(f"**Progress: {progress}%**")

                st.progress(progress / 100)

                # DISPLAY DEADLINE

                try:
                    project_deadline = date.fromisoformat(
                        str(
                            project.get(
                                "deadline",
                                date.today().isoformat()
                            )
                        )
                    )

                    st.caption(
                        f"Target date: "
                        f"{project_deadline.strftime('%d %b %Y')}"
                    )

                except (ValueError, TypeError):
                    project_deadline = date.today()
                    st.caption("Target date: Not available")

                # EDIT PROJECT DETAILS

                with st.expander("✏️ Edit Project Details"):

                    categories = [
                        "AI / Machine Learning",
                        "Development",
                        "Research",
                        "Personal",
                        "Academic",
                        "Other"
                    ]

                    current_category = project.get(
                        "category", "Other"
                    )

                    category_index = (
                        categories.index(current_category)
                        if current_category in categories
                        else categories.index("Other")
                    )

                    with st.form(
                        key=f"edit_project_form_{project_id}"
                    ):

                        edited_title = st.text_input(
                            "Project Name",
                            value=project.get("title", "")
                        )

                        edited_description = st.text_area(
                            "Project Description",
                            value=project.get("description", "")
                        )

                        edited_category = st.selectbox(
                            "Project Category",
                            categories,
                            index=category_index
                        )

                        edited_deadline = st.date_input(
                            "Target Completion Date",
                            value=project_deadline
                        )

                        edit_submitted = st.form_submit_button(
                            "💾 Save Project Details",
                            use_container_width=True
                        )

                    if edit_submitted:

                        if not edited_title.strip():

                            st.warning(
                                "Project name cannot be empty."
                            )

                        else:

                            update_item(
                                "projects",
                                project_id,
                                {
                                    "title": edited_title.strip(),
                                    "description": edited_description.strip(),
                                    "category": edited_category,
                                    "deadline": edited_deadline.isoformat()
                                }
                            )

                            st.success(
                                "Project details updated successfully! 💜"
                            )

                            st.rerun()

                # MANAGE PROJECT PROGRESS

                with st.expander("📊 Manage Project Progress"):

                    new_progress = st.slider(
                        "Project Progress",
                        min_value=0,
                        max_value=100,
                        value=progress,
                        key=f"progress_{project_id}"
                    )

                    statuses = [
                        "Not Started",
                        "In Progress",
                        "Completed"
                    ]

                    current_status = project.get(
                        "status", "Not Started"
                    )

                    new_status = st.selectbox(
                        "Project Status",
                        statuses,
                        index=(
                            statuses.index(current_status)
                            if current_status in statuses
                            else 0
                        ),
                        key=f"status_{project_id}"
                    )

                    if st.button(
                        "Save Progress",
                        key=f"save_project_{project_id}",
                        use_container_width=True
                    ):

                        if new_status == "Completed":
                            new_progress = 100

                        elif new_status == "Not Started":
                            new_progress = 0

                        update_item(
                            "projects",
                            project_id,
                            {
                                "progress": new_progress,
                                "status": new_status
                            }
                        )

                        st.success(
                            "Project progress updated successfully!"
                        )

                        st.rerun()
