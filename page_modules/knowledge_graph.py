import streamlit as st
import numpy as np
import re
import textwrap
from itertools import combinations

from backend.database import get_items
from backend.vector_database import get_embedding_model


# ==========================================
# TEXT PROCESSING
# ==========================================

def clean_text(value):

    if isinstance(value, dict):
        return " ".join(
            str(v) for k, v in value.items()
            if v is not None and k not in ["id", "stored_name"]
        )

    if isinstance(value, list):
        return " ".join(str(v) for v in value)

    return str(value)


def get_keywords(text):

    stop_words = {
        "the", "and", "for", "with", "this", "that",
        "from", "have", "your", "about", "into", "are",
        "was", "were", "will", "would", "could", "should",
        "not", "but", "you", "has", "had", "its", "our",
        "their", "what", "when", "where", "which", "how",
        "all", "can", "get", "use", "used", "using",
        "one", "two", "also", "been", "being", "very",
        "more", "some", "any", "new", "old", "my"
    }

    words = re.findall(r"[a-zA-Z0-9]+", text.lower())

    return {
        word for word in words
        if len(word) > 2 and word not in stop_words
    }


def escape_dot(text):

    return (
        str(text)
        .replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", " ")
    )


def make_node_label(emoji, title, width=26, max_lines=2):

    # Wrap long titles onto up to two lines so nodes
    # stay readable instead of becoming one wide line.

    text = f"{emoji} {title}"

    lines = textwrap.wrap(
        text,
        width=width,
        max_lines=max_lines,
        placeholder="..."
    ) or [text]

    # "\\n" is the literal two-character sequence that
    # Graphviz reads as a line break inside a label.
    return "\\n".join(escape_dot(line) for line in lines)


# ==========================================
# COLLECT DATA FROM SQLITE
# ==========================================

def collect_knowledge_records():

    records = []

    sources = [
        ("memories", "Memory", "💜"),
        ("notes", "Note", "📝"),
        ("tasks", "Task", "📌"),
        ("projects", "Project", "🚀")
    ]

    for key, category, emoji in sources:

        items = get_items(key)

        for index, item in enumerate(items):

            if not isinstance(item, dict):
                continue

            title = (
                item.get("title")
                or item.get("name")
                or f"{category} {index + 1}"
            )

            content = clean_text(item)

            record_id = item.get("id", f"{key}_{index}")

            document = f"{title}. {content}"

            records.append({
                "id": f"{key}_{record_id}",
                "title": str(title),
                "content": content,
                "document": document,
                "category": category,
                "emoji": emoji,
                "keywords": get_keywords(document)
            })

    return records


# ==========================================
# SEMANTIC EMBEDDINGS
# ==========================================

@st.cache_data(show_spinner=False)
def generate_embeddings(documents):

    model = get_embedding_model()

    embeddings = model.encode(
        list(documents),
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    return embeddings


# ==========================================
# SEMANTIC SIMILARITY
# ==========================================

def calculate_similarity_matrix(embeddings):

    # Embeddings are already normalized.
    # Their dot product gives cosine similarity.

    similarity_matrix = np.dot(
        embeddings,
        embeddings.T
    )

    return similarity_matrix


# ==========================================
# AUTOMATIC RELATIONSHIP DETECTION
# ==========================================

def find_semantic_connections(
    records,
    similarity_matrix,
    threshold=0.48,
    max_connections=3
):

    candidates = []

    for first_index, second_index in combinations(
        range(len(records)), 2
    ):

        similarity = float(
            similarity_matrix[first_index, second_index]
        )

        if similarity >= threshold:

            candidates.append({
                "source": records[first_index]["id"],
                "target": records[second_index]["id"],
                "source_index": first_index,
                "target_index": second_index,
                "similarity": similarity
            })

    # Strongest relationships first
    candidates.sort(
        key=lambda edge: edge["similarity"],
        reverse=True
    )

    # Limit the number of connections per node
    edges = []
    node_degrees = {}

    for edge in candidates:

        source = edge["source"]
        target = edge["target"]

        source_degree = node_degrees.get(source, 0)
        target_degree = node_degrees.get(target, 0)

        if (
            source_degree < max_connections
            and target_degree < max_connections
        ):

            edges.append(edge)

            node_degrees[source] = source_degree + 1
            node_degrees[target] = target_degree + 1

    return edges


# ==========================================
# GET RELATED KNOWLEDGE
# ==========================================

def get_related_items(
    selected_index,
    records,
    similarity_matrix,
    top_k=5
):

    similarities = similarity_matrix[selected_index]

    related_indices = np.argsort(
        similarities
    )[::-1]

    related_items = []

    for index in related_indices:

        if index == selected_index:
            continue

        score = float(similarities[index])

        related_items.append({
            "record": records[index],
            "similarity": score
        })

        if len(related_items) >= top_k:
            break

    return related_items


# ==========================================
# MAIN PAGE
# ==========================================

def render_knowledge_graph():

    st.title("🧠 Knowledge Graph")

    st.write(
        "Discover intelligent connections between "
        "your memories, notes, tasks and projects."
    )

    st.divider()

    # ======================================
    # LOAD RECORDS
    # ======================================

    records = collect_knowledge_records()

    if not records:

        st.info(
            "Your Knowledge Graph is empty. "
            "Start by adding memories, notes, tasks or projects."
        )

        return

    # ======================================
    # GENERATE EMBEDDINGS
    # ======================================

    documents = tuple(
        item["document"] for item in records
    )

    try:

        with st.spinner(
            "🧠 Understanding relationships between your knowledge..."
        ):

            embeddings = generate_embeddings(documents)

            similarity_matrix = calculate_similarity_matrix(
                embeddings
            )

    except Exception as error:

        st.error(
            "Unable to generate semantic relationships."
        )

        st.caption(str(error))

        return

    # ======================================
    # RELATIONSHIP SETTINGS
    # ======================================

    st.subheader("⚙️ Relationship Settings")

    col1, col2 = st.columns(2)

    with col1:

        threshold = st.slider(
            "Similarity threshold",
            min_value=0.30,
            max_value=0.85,
            value=0.48,
            step=0.05,
            help="Higher values show stronger semantic relationships."
        )

    with col2:

        max_connections = st.slider(
            "Maximum connections per item",
            min_value=1,
            max_value=6,
            value=3
        )

    edges = find_semantic_connections(
        records,
        similarity_matrix,
        threshold,
        max_connections
    )

    # ======================================
    # DASHBOARD METRICS
    # ======================================

    st.divider()

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "Knowledge Nodes",
            len(records)
        )

    with col2:

        st.metric(
            "Connections",
            len(edges)
        )

    with col3:

        st.metric(
            "Content Types",
            len(set(
                item["category"] for item in records
            ))
        )

    with col4:

        st.metric(
            "Embedding Dimensions",
            embeddings.shape[1]
        )

    st.divider()

    # ======================================
    # FILTERS
    # ======================================

    st.subheader("🔍 Explore Your Knowledge")

    col1, col2 = st.columns(2)

    with col1:

        selected_category = st.selectbox(
            "Content type",
            [
                "All",
                "Memory",
                "Note",
                "Task",
                "Project"
            ]
        )

    with col2:

        search = st.text_input(
            "Search knowledge",
            placeholder="Search your saved information..."
        )

    filtered_records = [
        item for item in records
        if (
            selected_category == "All"
            or item["category"] == selected_category
        )
        and (
            search.lower() in item["title"].lower()
            or search.lower() in item["content"].lower()
        )
    ]

    filtered_ids = {
        item["id"] for item in filtered_records
    }

    filtered_edges = [
        edge for edge in edges
        if (
            edge["source"] in filtered_ids
            and edge["target"] in filtered_ids
        )
    ]

    st.caption(
        f"Showing {len(filtered_records)} items "
        f"and {len(filtered_edges)} connections."
    )

    # ======================================
    # GRAPH VISUALIZATION
    # ======================================

    st.divider()

    st.subheader("🌐 Your Connected Knowledge")

    if not filtered_records:

        st.info("No matching knowledge items found.")

    else:

        category_colors = {
            "Memory": "#38205C",
            "Note": "#233B60",
            "Task": "#49331C",
            "Project": "#244A3B"
        }

        dot = """
        graph KnowledgeGraph {

            graph [
                bgcolor="transparent",
                rankdir="LR",
                overlap=false,
                splines=true,
                pad="0.5",
                nodesep="0.55",
                ranksep="1.4"
            ];

            node [
                style="filled,rounded",
                shape="box",
                color="#9147F5",
                fontcolor="#F7F0FF",
                fontname="Arial",
                fontsize=13,
                margin="0.25,0.16",
                width="2.8"
            ];

            edge [
                color="#9147F5",
                fontcolor="#C69AFF",
                fontname="Arial",
                fontsize=11,
                penwidth=1.5
            ];
        """

        # Nodes
        for item in filtered_records:

            node_id = escape_dot(item["id"])

            label = make_node_label(
                item["emoji"],
                item["title"]
            )

            fill_color = category_colors.get(
                item["category"],
                "#21143D"
            )

            dot += (
                f'\n"{node_id}" '
                f'[label="{label}", fillcolor="{fill_color}"];'
            )

        # Edges
        for edge in filtered_edges:

            source = escape_dot(edge["source"])
            target = escape_dot(edge["target"])

            similarity = edge["similarity"]

            dot += (
                f'\n"{source}" -- "{target}" '
                f'[label="{similarity:.2f}", '
                f'penwidth="{1 + similarity * 3}"];'
            )

        dot += "\n}"

        st.graphviz_chart(
            dot,
            use_container_width=True
        )

        st.caption(
            "Connections are based on cosine similarity "
            "between sentence embeddings."
        )

    # ======================================
    # INTERACTIVE KNOWLEDGE EXPLORER
    # ======================================

    st.divider()

    st.subheader("🔎 Interactive Knowledge Explorer")

    if filtered_records:

        record_lookup = {
            item["id"]: index
            for index, item in enumerate(records)
        }

        selected_id = st.selectbox(
            "Choose a knowledge item",
            options=[
                item["id"] for item in filtered_records
            ],
            format_func=lambda item_id: next(
                (
                    f"{item['emoji']} {item['title']}"
                    for item in filtered_records
                    if item["id"] == item_id
                ),
                item_id
            ),
            key="knowledge_explorer_selection"
        )

        selected_index = record_lookup[selected_id]

        selected_item = records[selected_index]

        with st.container(border=True):

            st.markdown(
                f"### {selected_item['emoji']} "
                f"{selected_item['title']}"
            )

            st.caption(
                f"Category: {selected_item['category']}"
            )

            st.write(selected_item["content"])

        # ==================================
        # RELATED INFORMATION SUGGESTIONS
        # ==================================

        st.markdown("### ✨ Related Information")

        related_items = get_related_items(
            selected_index,
            records,
            similarity_matrix,
            top_k=5
        )

        related_items = [
            item for item in related_items
            if item["similarity"] >= threshold
        ]

        if related_items:

            for related in related_items:

                item = related["record"]

                similarity = related["similarity"]

                with st.container(border=True):

                    col1, col2 = st.columns([3, 1])

                    with col1:

                        st.markdown(
                            f"**{item['emoji']} {item['title']}**"
                        )

                        st.caption(item["category"])

                    with col2:

                        st.metric(
                            "Similarity",
                            f"{similarity * 100:.1f}%"
                        )

                    st.write(item["content"][:300])

        else:

            st.info(
                "No strongly related items found. "
                "Try lowering the similarity threshold."
            )

    # ======================================
    # CONNECTION DETAILS
    # ======================================

    st.divider()

    st.subheader("🔗 Connection Details")

    if filtered_edges:

        lookup = {
            item["id"]: item
            for item in filtered_records
        }

        for edge in filtered_edges:

            first = lookup[edge["source"]]
            second = lookup[edge["target"]]

            with st.container(border=True):

                st.markdown(
                    f"**{first['emoji']} {first['title']}**"
                )

                st.write("↕️ Semantically connected to")

                st.markdown(
                    f"**{second['emoji']} {second['title']}**"
                )

                st.progress(
                    min(edge["similarity"], 1.0)
                )

                st.caption(
                    f"Cosine similarity: "
                    f"{edge['similarity']:.4f}"
                )

    else:

        st.info(
            "No connections meet the current similarity threshold."
        )

    # ======================================
    # ALL KNOWLEDGE ITEMS
    # ======================================

    st.divider()

    st.subheader("📚 All Knowledge Items")

    if filtered_records:

        for item in filtered_records:

            with st.expander(
                f"{item['emoji']} {item['title']}"
            ):

                st.write(
                    "**Type:**",
                    item["category"]
                )

                st.write(
                    "**Content:**",
                    item["content"]
                )

                st.caption(
                    "Keywords: "
                    + ", ".join(sorted(item["keywords"]))
                )

    else:

        st.info("No knowledge items available.")