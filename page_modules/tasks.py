import streamlit as st
import uuid
from datetime import datetime, date, timedelta

from backend.database import (
    initialize_database,
    save_item,
    get_items,
    update_item,
    delete_item
)


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def parse_deadline(task):
    """Convert the stored deadline into a date object."""

    deadline = task.get("deadline")

    if not deadline:
        return None

    try:
        return date.fromisoformat(str(deadline)[:10])
    except (ValueError, TypeError):
        return None


def get_task_status(task, today=None):
    """Determine the current status of a task."""

    if today is None:
        today = date.today()

    if task.get("completed", False):
        return "Completed"

    deadline = parse_deadline(task)

    if deadline is None:
        return "No Deadline"

    if deadline < today:
        return "Overdue"

    if deadline == today:
        return "Due Today"

    return "Upcoming"


def task_sort_key(task):
    """Sort tasks by urgency and priority."""

    status_order = {
        "Overdue": 0,
        "Due Today": 1,
        "Upcoming": 2,
        "No Deadline": 3,
        "Completed": 4
    }

    priority_order = {
        "High": 0,
        "Medium": 1,
        "Low": 2
    }

    status = get_task_status(task)
    priority = task.get("priority", "Medium")
    deadline = parse_deadline(task)

    return (
        status_order.get(status, 5),
        priority_order.get(priority, 3),
        deadline or date.max,
        task.get("created_at", "")
    )


def format_deadline(task):
    """Display a readable deadline."""

    deadline = parse_deadline(task)

    if deadline is None:
        return "No deadline"

    return deadline.strftime("%d %b %Y")


# =========================================================
# SMART TASK INTELLIGENCE
# =========================================================

def render_smart_task_intelligence(tasks):
    """Display rule-based task insights."""

    today = date.today()

    overdue_tasks = [
        task for task in tasks
        if get_task_status(task, today) == "Overdue"
    ]

    due_today_tasks = [
        task for task in tasks
        if get_task_status(task, today) == "Due Today"
    ]

    high_priority_tasks = [
        task for task in tasks
        if task.get("priority") == "High"
        and not task.get("completed", False)
    ]

    completed_tasks = [
        task for task in tasks
        if task.get("completed", False)
    ]

    pending_tasks = [
        task for task in tasks
        if not task.get("completed", False)
    ]

    st.subheader("Smart Task Intelligence")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Overdue", len(overdue_tasks))

    with col2:
        st.metric("Due Today", len(due_today_tasks))

    with col3:
        st.metric("High Priority", len(high_priority_tasks))

    with col4:
        st.metric("Completed", len(completed_tasks))

    # Overdue warning
    if overdue_tasks:
        st.warning(
            f"You have {len(overdue_tasks)} overdue task(s). "
            "Consider completing these first."
        )

        with st.expander("View Overdue Tasks"):
            for task in overdue_tasks:
                st.write(
                    f"**{task.get('title', 'Untitled')}** "
                    f"— Deadline: {format_deadline(task)}"
                )

    # Due today warning
    if due_today_tasks:
        st.info(
            f"You have {len(due_today_tasks)} task(s) due today."
        )

    # Recommended focus
    st.markdown("### Recommended Focus")

    recommended_tasks = sorted(
        pending_tasks,
        key=task_sort_key
    )[:3]

    if recommended_tasks:
        for index, task in enumerate(recommended_tasks, start=1):
            status = get_task_status(task)

            st.markdown(
                f"**{index}. {task.get('title', 'Untitled')}**"
                f"  \nPriority: {task.get('priority', 'Medium')}"
                f" | Status: {status}"
                f" | Deadline: {format_deadline(task)}"
            )
    else:
        st.success("Great! You have no pending tasks.")

    # Completion insight
    total_tasks = len(tasks)

    if total_tasks:
        completion_percentage = (
            len(completed_tasks) / total_tasks
        ) * 100

        st.markdown("### Overall Progress")

        st.progress(completion_percentage / 100)

        st.caption(
            f"You have completed {len(completed_tasks)} "
            f"out of {total_tasks} tasks "
            f"({completion_percentage:.1f}%)."
        )


# =========================================================
# CREATE TASK
# =========================================================

def render_create_task():

    st.subheader("Create a New Task")

    with st.form("create_task_form", clear_on_submit=True):

        title = st.text_input(
            "Task Title",
            placeholder="Enter your task title..."
        )

        description = st.text_area(
            "Description",
            placeholder="Describe your task..."
        )

        col1, col2 = st.columns(2)

        with col1:
            priority = st.selectbox(
                "Priority",
                ["High", "Medium", "Low"],
                index=1
            )

        with col2:
            deadline = st.date_input(
                "Deadline",
                value=None,
                min_value=None
            )

        submitted = st.form_submit_button(
            "Create Task",
            use_container_width=True
        )

        if submitted:

            if not title.strip():
                st.error("Please enter a task title.")

            else:

                task = {
                    "id": str(uuid.uuid4()),
                    "title": title.strip(),
                    "description": description.strip(),
                    "priority": priority,
                    "deadline": (
                        deadline.isoformat()
                        if deadline
                        else None
                    ),
                    "completed": False,
                    "created_at": datetime.now().isoformat(),
                    "updated_at": datetime.now().isoformat()
                }

                save_item("tasks", task)

                st.success("Task created successfully!")
                st.rerun()


# =========================================================
# EDIT TASK
# =========================================================

def render_edit_task(task):

    task_id = task.get("id")

    with st.expander(
        f"Edit: {task.get('title', 'Untitled')}"
    ):

        with st.form(f"edit_task_form_{task_id}"):

            title = st.text_input(
                "Task Title",
                value=task.get("title", "")
            )

            description = st.text_area(
                "Description",
                value=task.get("description", "")
            )

            priorities = ["High", "Medium", "Low"]

            current_priority = task.get("priority", "Medium")

            priority_index = (
                priorities.index(current_priority)
                if current_priority in priorities
                else 1
            )

            priority = st.selectbox(
                "Priority",
                priorities,
                index=priority_index
            )

            current_deadline = parse_deadline(task)

            deadline = st.date_input(
                "Deadline",
                value=current_deadline,
                key=f"edit_deadline_{task_id}"
            )

            submitted = st.form_submit_button(
                "Update Task",
                use_container_width=True
            )

            if submitted:

                if not title.strip():
                    st.error("Task title cannot be empty.")

                else:

                    updated_data = {
                        "title": title.strip(),
                        "description": description.strip(),
                        "priority": priority,
                        "deadline": (
                            deadline.isoformat()
                            if deadline
                            else None
                        ),
                        "updated_at": datetime.now().isoformat()
                    }

                    success = update_item(
                        "tasks",
                        task_id,
                        updated_data
                    )

                    if success:
                        st.success("Task updated successfully!")
                        st.rerun()

                    else:
                        st.error("Could not update the task.")


# =========================================================
# TASK CARD
# =========================================================

def render_task_card(task):

    task_id = task.get("id")
    title = task.get("title", "Untitled")
    description = task.get("description", "")
    priority = task.get("priority", "Medium")
    completed = task.get("completed", False)

    status = get_task_status(task)

    with st.container(border=True):

        col1, col2 = st.columns([5, 1])

        with col1:

            if completed:
                st.markdown(f"### ~~{title}~~")
            else:
                st.markdown(f"### {title}")

        with col2:

            if status == "Overdue":
                st.error("Overdue")

            elif status == "Due Today":
                st.warning("Due Today")

            elif status == "Completed":
                st.success("Completed")

            else:
                st.caption(status)

        if description:
            st.write(description)

        col1, col2, col3 = st.columns(3)

        with col1:
            st.caption(f"Priority: **{priority}**")

        with col2:
            st.caption(
                f"Deadline: **{format_deadline(task)}**"
            )

        with col3:
            st.caption(
                f"Status: **{status}**"
            )

        action1, action2, action3 = st.columns(3)

        with action1:

            button_label = (
                "Undo Complete"
                if completed
                else "Mark Complete"
            )

            if st.button(
                button_label,
                key=f"complete_{task_id}",
                use_container_width=True
            ):

                success = update_item(
                    "tasks",
                    task_id,
                    {
                        "completed": not completed,
                        "updated_at": datetime.now().isoformat()
                    }
                )

                if success:
                    st.rerun()
                else:
                    st.error("Could not update task status.")

        with action2:

            if st.button(
                "Edit",
                key=f"edit_{task_id}",
                use_container_width=True
            ):

                st.session_state[
                    f"show_edit_{task_id}"
                ] = not st.session_state.get(
                    f"show_edit_{task_id}",
                    False
                )

                st.rerun()

        with action3:

            if st.button(
                "Delete",
                key=f"delete_{task_id}",
                use_container_width=True
            ):

                st.session_state[
                    f"confirm_delete_{task_id}"
                ] = True

                st.rerun()

        if st.session_state.get(
            f"confirm_delete_{task_id}",
            False
        ):

            st.warning(
                f"Are you sure you want to delete '{title}'?"
            )

            confirm_col1, confirm_col2 = st.columns(2)

            with confirm_col1:

                if st.button(
                    "Yes, Delete",
                    key=f"yes_delete_{task_id}"
                ):

                    success = delete_item(
                        "tasks",
                        task_id
                    )

                    if success:
                        st.session_state.pop(
                            f"confirm_delete_{task_id}",
                            None
                        )
                        st.success("Task deleted.")
                        st.rerun()

                    else:
                        st.error("Could not delete task.")

            with confirm_col2:

                if st.button(
                    "Cancel",
                    key=f"cancel_delete_{task_id}"
                ):

                    st.session_state.pop(
                        f"confirm_delete_{task_id}",
                        None
                    )

                    st.rerun()

        if st.session_state.get(
            f"show_edit_{task_id}",
            False
        ):
            render_edit_task(task)


# =========================================================
# FILTER TASKS
# =========================================================

def filter_tasks(tasks):

    st.subheader("Find Your Tasks")

    col1, col2, col3 = st.columns(3)

    with col1:

        search_query = st.text_input(
            "Search Tasks",
            placeholder="Search by title..."
        )

    with col2:

        status_filter = st.selectbox(
            "Filter by Status",
            [
                "All",
                "Pending",
                "Completed",
                "Overdue",
                "Due Today",
                "Upcoming",
                "No Deadline"
            ]
        )

    with col3:

        priority_filter = st.selectbox(
            "Filter by Priority",
            ["All", "High", "Medium", "Low"]
        )

    filtered_tasks = []

    for task in tasks:

        title = task.get("title", "").lower()
        description = task.get("description", "").lower()

        # Search filter
        if search_query:
            query = search_query.lower()

            if query not in title and query not in description:
                continue

        # Status filter
        task_status = get_task_status(task)

        if status_filter == "Pending":
            if task.get("completed", False):
                continue

        elif status_filter != "All":

            if task_status != status_filter:
                continue

        # Priority filter
        if priority_filter != "All":

            if task.get("priority", "Medium") != priority_filter:
                continue

        filtered_tasks.append(task)

    return filtered_tasks


# =========================================================
# MAIN TASK PAGE
# =========================================================

def render_tasks():

    initialize_database()

    st.title("Task Management")
    st.caption(
        "Organize your work, prioritize important tasks "
        "and stay productive."
    )

    st.divider()

    # Load tasks from SQLite
    tasks = get_items("tasks")

    if tasks is None:
        tasks = []

    # Create task section
    render_create_task()

    st.divider()

    # Refresh task list after loading
    tasks = get_items("tasks") or []

    # Statistics
    total_tasks = len(tasks)

    completed_tasks = [
        task for task in tasks
        if task.get("completed", False)
    ]

    pending_tasks = [
        task for task in tasks
        if not task.get("completed", False)
    ]

    overdue_tasks = [
        task for task in pending_tasks
        if get_task_status(task) == "Overdue"
    ]

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Tasks", total_tasks)

    with col2:
        st.metric("Pending", len(pending_tasks))

    with col3:
        st.metric("Completed", len(completed_tasks))

    with col4:
        st.metric("Overdue", len(overdue_tasks))

    st.divider()

    # Smart intelligence
    if tasks:
        render_smart_task_intelligence(tasks)

        st.divider()

    # Task list
    st.subheader("Your Tasks")

    if not tasks:

        st.info(
            "You haven't created any tasks yet. "
            "Create your first task above!"
        )

        return

    filtered_tasks = filter_tasks(tasks)

    # Sort tasks
    filtered_tasks = sorted(
        filtered_tasks,
        key=task_sort_key
    )

    st.caption(
        f"Showing {len(filtered_tasks)} "
        f"of {len(tasks)} tasks."
    )

    if not filtered_tasks:

        st.info(
            "No tasks match your search or filters."
        )

        return

    # Display tasks
    for task in filtered_tasks:

        render_task_card(task)

        st.write("")