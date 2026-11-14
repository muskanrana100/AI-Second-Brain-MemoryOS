
import streamlit as st
import uuid

from datetime import datetime, date

from backend.database import (
    initialize_database,
    save_item,
    get_items,
    update_item,
    delete_item
)


def render_tasks():

    st.title("✅ Tasks Management")
    st.write("Organize your tasks and track your productivity.")

    initialize_database()

    # Load tasks from SQLite
    tasks = get_items("tasks")

    # --------------------------------
    # CREATE TASK
    # --------------------------------

    st.subheader("➕ Create New Task")

    with st.form("create_task_form", clear_on_submit=True):

        title = st.text_input("Task Title")

        description = st.text_area("Description")

        priority = st.selectbox(
            "Priority",
            ["Low", "Medium", "High"]
        )

        deadline = st.date_input(
            "Deadline",
            value=date.today()
        )

        submit = st.form_submit_button(
            "Add Task",
            use_container_width=True
        )

        if submit:

            if not title.strip():
                st.warning("Please enter a task title.")

            else:

                task = {
                    "id": str(uuid.uuid4()),
                    "title": title.strip(),
                    "description": description.strip(),
                    "priority": priority,
                    "deadline": deadline.isoformat(),
                    "completed": False,
                    "created_at": datetime.now().isoformat()
                }

                save_item("tasks", task)

                st.success("Task added successfully!")
                st.rerun()

    st.divider()

    # --------------------------------
    # STATISTICS
    # --------------------------------

    tasks = get_items("tasks")

    total = len(tasks)

    completed = sum(
        1 for task in tasks
        if task.get("completed", False)
    )

    pending = total - completed

    overdue = 0

    for task in tasks:
        try:
            task_date = date.fromisoformat(task["deadline"])

            if (
                not task.get("completed", False)
                and task_date < date.today()
            ):
                overdue += 1

        except (ValueError, TypeError, KeyError):
            pass

    st.subheader("📊 Task Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Tasks", total)
    col2.metric("Completed", completed)
    col3.metric("Pending", pending)
    col4.metric("Overdue", overdue)

    st.divider()

    # --------------------------------
    # SEARCH AND FILTER
    # --------------------------------

    st.subheader("📋 Your Tasks")

    search = st.text_input(
        "🔍 Search Tasks",
        placeholder="Search by task title..."
    )

    col1, col2 = st.columns(2)

    with col1:
        status_filter = st.selectbox(
            "Filter by Status",
            ["All", "Pending", "Completed"]
        )

    with col2:
        priority_filter = st.selectbox(
            "Filter by Priority",
            ["All", "Low", "Medium", "High"]
        )

    filtered_tasks = []

    for task in tasks:

        matches_search = (
            search.lower() in task.get("title", "").lower()
            or search.lower() in task.get("description", "").lower()
        )

        is_completed = task.get("completed", False)

        matches_status = (
            status_filter == "All"
            or (status_filter == "Completed" and is_completed)
            or (status_filter == "Pending" and not is_completed)
        )

        matches_priority = (
            priority_filter == "All"
            or priority_filter == task.get("priority", "Medium")
        )

        if matches_search and matches_status and matches_priority:
            filtered_tasks.append(task)

    # --------------------------------
    # DISPLAY TASKS
    # --------------------------------

    if not filtered_tasks:

        st.info("No tasks found. Create your first task!")

    else:

        for task in filtered_tasks:

            task_id = task["id"]
            is_completed = task.get("completed", False)

            with st.container(border=True):

                # TASK INFORMATION

                if is_completed:
                    st.markdown(f"### ~~{task['title']}~~")
                    st.success("Completed")
                else:
                    st.markdown(f"### 📌 {task['title']}")

                st.write(task.get("description", ""))

                st.caption(
                    f"Priority: {task.get('priority', 'Medium')} | "
                    f"Deadline: {task.get('deadline', 'Not set')}"
                )

                try:
                    task_date = date.fromisoformat(task["deadline"])

                    if not is_completed and task_date < date.today():
                        st.error("⚠️ This task is overdue!")

                except (ValueError, TypeError, KeyError):
                    pass

                st.divider()

                # --------------------------------
                # COMPLETE / UNDO
                # --------------------------------

                if st.button(
                    "↩️ Undo Completion" if is_completed
                    else "✅ Mark as Completed",
                    key=f"complete_{task_id}",
                    use_container_width=True
                ):

                    update_item(
                        "tasks",
                        task_id,
                        {"completed": not is_completed}
                    )

                    st.rerun()

                # --------------------------------
                # EDIT TASK BUTTON
                # --------------------------------

                if st.button(
                    "✏️ Edit Task",
                    key=f"edit_button_{task_id}",
                    use_container_width=True
                ):

                    st.session_state[f"editing_{task_id}"] = (
                        not st.session_state.get(
                            f"editing_{task_id}", False
                        )
                    )

                    st.rerun()

                # --------------------------------
                # EDIT FORM
                # --------------------------------

                if st.session_state.get(f"editing_{task_id}", False):

                    st.markdown("#### ✏️ Update Task Details")

                    with st.form(key=f"edit_form_{task_id}"):

                        edited_title = st.text_input(
                            "Task Title",
                            value=task.get("title", ""),
                            key=f"edit_title_{task_id}"
                        )

                        edited_description = st.text_area(
                            "Description",
                            value=task.get("description", ""),
                            key=f"edit_description_{task_id}"
                        )

                        priorities = ["Low", "Medium", "High"]

                        current_priority = task.get("priority", "Medium")

                        edited_priority = st.selectbox(
                            "Priority",
                            priorities,
                            index=priorities.index(current_priority)
                            if current_priority in priorities else 1,
                            key=f"edit_priority_{task_id}"
                        )

                        try:
                            current_deadline = date.fromisoformat(
                                task.get("deadline", date.today().isoformat())
                            )
                        except (ValueError, TypeError):
                            current_deadline = date.today()

                        edited_deadline = st.date_input(
                            "Deadline",
                            value=current_deadline,
                            key=f"edit_deadline_{task_id}"
                        )

                        save_changes = st.form_submit_button(
                            "💾 Save Changes",
                            use_container_width=True
                        )

                        if save_changes:

                            if not edited_title.strip():

                                st.warning("Task title cannot be empty.")

                            else:

                                updated_data = {
                                    "title": edited_title.strip(),
                                    "description": edited_description.strip(),
                                    "priority": edited_priority,
                                    "deadline": edited_deadline.isoformat()
                                }

                                update_item(
                                    "tasks",
                                    task_id,
                                    updated_data
                                )

                                st.session_state[
                                    f"editing_{task_id}"
                                ] = False

                                st.success("Task updated successfully!")

                                st.rerun()

                # --------------------------------
                # DELETE TASK
                # --------------------------------

                if st.button(
                    "🗑️ Delete Task",
                    key=f"delete_{task_id}",
                    use_container_width=True
                ):

                    delete_item("tasks", task_id)

                    st.session_state.pop(
                        f"editing_{task_id}", None
                    )

                    st.success("Task deleted successfully!")

                    st.rerun()
