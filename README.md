# 💜 MemoryOS — AI Second Brain

### Your Personal AI-Powered Knowledge Management System

**Capture • Organize • Connect • Remember**


An Demo Image

<img width="1600" height="716" alt="WhatsApp Image 2026-12-03 at 19 15 26" src="https://github.com/user-attachments/assets/0bff95c6-377e-4d45-825b-f38e50a103b5" />


## 🧠 About the Project

**MemoryOS — AI Second Brain** is an AI-powered personal knowledge management application designed to act as a user's digital second brain.

It provides a centralized workspace where users can capture, organize, manage, and retrieve their information, including notes, tasks, projects, and documents.

By integrating Google Gemini AI, Sentence Transformers, and ChromaDB, MemoryOS brings together traditional information management and AI-powered capabilities.

The goal is to make personal information easier to manage, access, and connect.


## 🎯 Problem Statement

In today's digital world, people collect information across multiple applications, documents, and platforms. Managing this scattered information can become difficult and time-consuming.

Some common challenges include:

- Difficulty organizing personal information.
- Losing track of important notes and ideas.
- Managing tasks and projects across different platforms.
- Difficulty retrieving previously stored information.
- Lack of connections between related pieces of knowledge.

MemoryOS addresses these challenges by bringing information management and AI capabilities into one unified platform.


## 🎯 Project Objectives

- Develop a centralized personal knowledge management system.
- Provide organized management of notes, tasks, and projects.
- Support document and file uploads.
- Integrate an AI assistant using Google Gemini.
- Explore semantic search using text embeddings and vector databases.
- Maintain persistent storage of application records.
- Provide an intuitive and visually appealing user interface.


## 🚀 Key Features

| Module | Description |
|---|---|
| 🏠 Home Dashboard | Centralized dashboard and application navigation |
| 📝 Notes | Create, view, edit, and delete notes |
| ✅ Tasks | Create and manage tasks and their statuses |
| 📁 Projects | Organize and manage project information |
| 📎 Assets | Upload, categorize, edit, delete, and download files |
| 🕸️ Knowledge Graph | Supports semantic knowledge relationships and visualization |
| 🤖 AI Assistant | Conversational interface powered by Google Gemini |
| 💬 Chat History | Manage assistant conversations |
| 🧩 Memory Extraction | Supports extracting useful information from conversations |
| ⚙️ Settings | Application configuration |


## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive web application |
| SQLite | Structured and persistent data storage |
| ChromaDB | Vector database |
| Sentence Transformers | Text embedding generation |
| Google Gemini API | AI-powered conversational capabilities |
| NetworkX | Graph and network operations |
| Plotly | Interactive visualizations |
| Pandas | Data processing |
| Python-dotenv | Environment variable management |


## 🏗️ Project Structure

```text
AI_Second_Brain/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .env.example
│
├── assets/
│   └── style.css
│
├── backend/
│   ├── database.py
│   ├── vector_database.py
│   ├── gemini_client.py
│   ├── chat_history.py
│   └── memory_extractor.py
│
├── database/
│   └── chroma_db/
│
├── page_modules/
│   ├── assets.py
│   ├── assistant.py
│   ├── knowledge_graph.py
│   ├── notes.py
│   ├── projects.py
│   ├── settings.py
│   └── tasks.py
│
└── uploads/
```

*Note: Local database files, uploaded files, virtual environments, and generated files are excluded from the public repository where appropriate.*


## ⚙️ Installation and Setup

Follow these steps to run MemoryOS on your local machine.


### 1. Clone the Repository

```bash
git clone https://github.com/muskanrana100/AI-Second-Brain-MemoryOS.git
cd AI-Second-Brain-MemoryOS
```


### 2. Create a Virtual Environment

```bash
python -m venv venv
```


### 3. Activate the Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```


### 4. Install Dependencies

```bash
pip install -r requirements.txt
```


### 5. Configure the Gemini API

Create a `.env` file in the root project directory.

Add your configuration:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_configured_model_name
```

Replace the example values with your actual API key and the model name supported by your application.

**Security:** Never upload your actual `.env` file or API key to GitHub.


### 6. Run the Application

```bash
python -m streamlit run app.py
```

Open the local URL displayed in the terminal to access MemoryOS.

## 🗄️ Database and Storage

MemoryOS uses two database technologies:

### SQLite

- Stores structured application records.
- Supports creating, retrieving, updating, and deleting records.
- Provides persistent storage for application information.

### ChromaDB

- Stores vector representations of information.
- Supports semantic similarity and knowledge retrieval workflows.

Uploaded files are maintained separately in the `uploads/` directory.


## 🎨 User Interface

MemoryOS uses a futuristic dark-purple visual theme with a clean dashboard layout and custom CSS styling.

The interface is designed to provide a modern and organized experience across the application's different modules.


## 🔮 Future Enhancements

- Advanced semantic search and information retrieval.
- Improved automatic memory extraction.
- Enhanced interactive knowledge graph.
- More contextual AI assistant capabilities.
- Fully responsive mobile interface.
- Cloud deployment and synchronization.
- Additional AI-powered productivity features.


## 👩‍💻 Contributor

### Muskan Rana
### Mikhil Raj

**Project Developer**

B.Tech — Computer Science and Engineering (Artificial Intelligence)

**Project Responsibilities:**

- Project planning and development.
- Python and Streamlit application development.
- Database design and integration.
- Google Gemini API integration.
- AI and vector database integration.
- User interface design and implementation.
- Application testing and documentation.


## 🌟 Project Vision

MemoryOS aims to transform the way people manage their personal information by combining artificial intelligence with structured knowledge management.

**One workspace. One connected knowledge system. Your digital second brain.**

---

**Built with 💜 and Python**

*MemoryOS — AI Second Brain*
