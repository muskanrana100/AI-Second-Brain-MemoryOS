# 🧠 MemoryOS — AI Second Brain

### Your Personal AI-Powered Knowledge Management System

**Capture. Organize. Connect. Remember.**

[![Live Demo](https://img.shields.io/badge/🚀_Live_Demo-Try_MemoryOS-A855F7?style=for-the-badge)](https://memoryos-ai-second-brain.streamlit.app/)
[![GitHub](https://img.shields.io/badge/GitHub-Repository-181717?style=for-the-badge&logo=github)](https://github.com/muskanrana100/AI-Second-Brain-MemoryOS)

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Application-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/AI-Gemini-8E75B2?style=flat-square)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?style=flat-square&logo=sqlite)
![ChromaDB](https://img.shields.io/badge/Vector_DB-ChromaDB-purple?style=flat-square)
![Status](https://img.shields.io/badge/Status-Deployed-success?style=flat-square)

---

## 🌟 About the Project

**MemoryOS (AI Second Brain)** is an AI-powered personal knowledge management application designed to help users capture, organize, manage, and retrieve their information from one centralized workspace.

In today's digital world, people collect information from multiple sources, including notes, documents, tasks, projects, and research materials. However, managing and remembering all this information efficiently can become difficult.

MemoryOS addresses this challenge by combining traditional information management with Generative AI and semantic search technologies.

It provides a centralized digital workspace where users can manage their knowledge and interact with an AI assistant.

**The vision:** Build a personal digital second brain that makes information easier to store, organize, connect, and access.

## 🎯 Problem Statement

People often struggle with:

- Managing information scattered across different platforms.
- Remembering important notes and ideas.
- Organizing tasks, projects, and resources.
- Finding previously stored information.
- Connecting related knowledge from different sources.

Traditional note-taking applications mainly focus on storing information. MemoryOS aims to go further by integrating AI-powered assistance and knowledge management capabilities into one platform.

## ✨ Key Features

### 📊 1. Dashboard

- Centralized overview of the workspace.
- Quick access to important sections.
- Organized interface for managing personal knowledge.

### 📝 2. Smart Notes

- Create and manage personal notes.
- Store information in a structured format.
- Edit and update saved notes.
- Maintain notes using persistent database storage.

### 📚 3. Knowledge Management

- Organize information in a centralized workspace.
- Maintain structured records for different types of content.
- Use vector database infrastructure for semantic knowledge capabilities.

### 🕸️ 4. Knowledge Graph

- Visualize relationships between knowledge items.
- Explore connections between stored information.
- Represent knowledge in a graph-based format.

### ✅ 5. Task Management

- Create and organize tasks.
- Track personal work and activities.
- Manage tasks from a centralized workspace.

### 🚀 6. Project Management

- Maintain project information.
- Organize project-related records.
- Keep important project details accessible.

### 📁 7. Asset Management

- Manage uploaded files and resources.
- Organize assets into categories.
- Keep study materials, research files, and project resources together.

### 🤖 8. AI Assistant

- Interact with a Generative AI-powered assistant.
- Ask questions and receive AI-generated responses.
- Use Gemini API integration for conversational assistance.

### 🧠 9. Memory Infrastructure

- Store structured information in SQLite.
- Use ChromaDB as vector database infrastructure.
- Use Sentence Transformers to generate text embeddings.
- Support semantic knowledge retrieval workflows.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive web application |
| Google Gemini API | Generative AI assistant |
| SQLite | Structured data storage |
| ChromaDB | Vector database |
| Sentence Transformers | Text embeddings |
| Pandas | Data handling |
| Plotly | Data visualization |
| NetworkX | Graph-based knowledge representation |
| python-dotenv | Environment configuration |

## 🏗️ Project Architecture

MemoryOS follows a modular architecture that separates the user interface, backend services, database operations, and AI functionality.

```text
                 ┌─────────────────────────┐
                 │       USER              │
                 └────────────┬────────────┘
                              │
                              ▼
                 ┌─────────────────────────┐
                 │    STREAMLIT FRONTEND   │
                 │                         │
                 │ Dashboard | Notes       │
                 │ Tasks     | Projects    │
                 │ Assets    | AI Assistant│
                 │ Knowledge Graph         │
                 └────────────┬────────────┘
                              │
                              ▼
                 ┌─────────────────────────┐
                 │      BACKEND LAYER      │
                 │                         │
                 │ Database Management     │
                 │ AI Integration          │
                 │ Memory Extraction       │
                 │ Chat History            │
                 │ Vector Search           │
                 └────────────┬────────────┘
                              │
                  ┌───────────┴───────────┐
                  ▼                       ▼
        ┌──────────────────┐    ┌──────────────────┐
        │  SQLite Database │    │    ChromaDB      │
        │                  │    │                  │
        │ Structured Data  │    │ Vector Storage   │
        └──────────────────┘    └──────────────────┘
                  │                       │
                  └───────────┬───────────┘
                              ▼
                 ┌─────────────────────────┐
                 │    GOOGLE GEMINI API    │
                 │                         │
                 │ Generative AI Responses │
                 └─────────────────────────┘
```

## 📂 Project Structure

```text
AI-Second-Brain-MemoryOS/
│
├── app.py
│
├── page_modules/
│   ├── notes.py
│   ├── tasks.py
│   ├── projects.py
│   ├── assets.py
│   ├── knowledge_graph.py
│   ├── assistant.py
│   └── settings.py
│
├── backend/
│   ├── database.py
│   ├── vector_database.py
│   ├── gemini_client.py
│   ├── chat_history.py
│   └── memory_extractor.py
│
├── assets/
│   └── style.css
│
├── database/
│   └── (Local database files)
│
├── uploads/
│   └── (Uploaded user files)
│
├── .streamlit/
│   └── config.toml
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

*Note: Local databases, uploaded user files, and environment secrets are excluded from the public repository.*

## ⚙️ Installation and Setup

Follow these steps to run MemoryOS locally.

### 1. Clone the Repository

```bash
git clone https://github.com/muskanrana100/AI-Second-Brain-MemoryOS.git
```

### 2. Navigate to the Project Directory

```bash
cd AI-Second-Brain-MemoryOS
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows:**

```powershell
venv\Scripts\activate
```

**macOS / Linux:**

```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the root directory.

Add your credentials:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_configured_model_name
```

Get your Gemini API key from:

https://aistudio.google.com/apikey

**Important:** Never upload your actual API key or `.env` file to GitHub.

### 6. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🔐 Environment Variables

| Variable | Description |
|---|---|
| `GEMINI_API_KEY` | API key used for Gemini integration |
| `GEMINI_MODEL` | Configured Gemini model name |

For Streamlit Community Cloud, configure these values through the application's Secrets settings.

## 🌐 Live Application

Experience MemoryOS directly in your browser:

[🚀 Launch MemoryOS — Live Application](https://memoryos-ai-second-brain.streamlit.app/)

The application is deployed using Streamlit Community Cloud.

## 🧪 Testing and Validation

The application has been manually tested for its main workflows, including:

- Application startup and dashboard loading.
- Creating and saving notes.
- Checking note persistence during a browser refresh.
- Accessing application modules.
- Testing the AI Assistant with a sample prompt.
- Verifying the deployed application.

Further testing is needed to evaluate semantic retrieval quality, memory extraction accuracy, and long-term cloud data persistence.

## 🔮 Future Enhancements

MemoryOS is designed with scope for further development.

Potential improvements include:

- Advanced semantic search across all stored knowledge.
- More reliable automatic memory extraction.
- Improved contextual AI responses.
- Document summarization and question answering.
- Enhanced knowledge graph relationships.
- User authentication and personalized workspaces.
- Cloud-based persistent storage and backup.
- Improved file processing and document indexing.
- Advanced analytics and productivity insights.

## 🎓 Project Information

| Detail | Information |
|---|---|
| Project Name | MemoryOS — AI Second Brain |
| Domain | Artificial Intelligence / Generative AI |
| Project Type | Web-Based AI Application |
| Frontend | Streamlit |
| Backend | Python |
| AI Integration | Google Gemini API |
| Database | SQLite and ChromaDB |
| Developer | Muskan Rana |
| Degree | B.Tech — Computer Science and Engineering (AI) |

## 👩‍💻 Developer

**Muskan Rana** , **Mikhil Raj**

B.Tech — Computer Science and Engineering (Artificial Intelligence)

Third Year Student

- GitHub: [@muskanrana100](https://github.com/muskanrana100), [@mikhil-spec](https://github.com/mikhil-spec)
- Project Repository: [AI-Second-Brain-MemoryOS](https://github.com/muskanrana100/AI-Second-Brain-MemoryOS)
- Live Application: [MemoryOS](https://memoryos-ai-second-brain.streamlit.app/)

## 📜 License

This project is currently developed as an academic project. Please contact the developer before redistributing or reusing substantial portions of the source code.

## 💜 Final Thoughts

MemoryOS represents an exploration of how Artificial Intelligence and Generative AI can improve the way people manage and interact with personal knowledge.

Rather than simply storing information, the goal is to build a system that helps people organize their thoughts, connect ideas, and make their information more accessible.

**MemoryOS — Because your ideas deserve a second brain.**

---

**Built with 💜, Python, and AI.**
