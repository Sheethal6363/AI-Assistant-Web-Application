# NexusAI — AI Chatbot Web Application 🤖✨

A modern, production-ready, full-stack **AI Chatbot Web Application** built with Python (Flask), SQLAlchemy (SQLite), modular AI provider abstraction (OpenAI API + smart fallback Mock AI), and a responsive HTML5/CSS3/JavaScript frontend with Dark/Light mode, voice input (Web Speech API), Markdown rendering, code highlighting, and chat history export.

---

## 🌟 Key Features

- 💬 **Interactive Conversational AI**: Seamless user-AI chat interface with context memory retention across multiple message exchanges.
- 🎨 **Modern High-Impact UI/UX**: Crafted with modern typography, glassmorphism card components, vibrant HSL themes, and dynamic dark/light mode toggle.
- 🎤 **Voice Input (Speech-to-Text)**: Dictate prompts directly using the browser's Web Speech API.
- 📝 **Markdown & Code Highlighting**: Full support for headers, lists, code syntax highlighting (via Highlight.js), and one-click code copy buttons.
- ⚡ **Pulsing Loading Animation**: Realistic typing indicator (`AI is thinking... ● ● ●`) ensures the application never feels frozen.
- 🗂️ **Persistent Chat History & Search**: Save, rename, search, pin, delete, and export conversations (`.md` / `.txt`).
- 🔐 **User Authentication**: Secure user registration, password hashing (`Werkzeug`), and session management.
- 🔌 **Modular AI Provider Architecture**: Switch easily between OpenAI, Gemini, Groq, or the built-in intelligent `MockProvider` for instant offline/demo testing.
- 🛡️ **Robust Security**: Sanitized inputs, protected `.env` API keys, CORS configuration, and friendly error handlers.
- 📱 **Fully Responsive**: Mobile-first drawer sidebar and touch-friendly layout for phone, tablet, and desktop viewports.

---

## 🛠️ Technology Stack

- **Frontend**: HTML5, Vanilla CSS3 (Custom Variables, Dark/Light Themes), JavaScript (ES6+), FontAwesome 6, Marked.js, Highlight.js.
- **Backend**: Python 3.11+, Flask 3.0, Flask-CORS, python-dotenv.
- **Database**: SQLite3 default via Flask-SQLAlchemy (User, Conversation, Message models).
- **AI Integration**: Modular `AIService` supporting `OpenAIProvider` (`gpt-4o-mini`, `gpt-3.5-turbo`) and `MockProvider`.
- **Testing**: Pytest automated test suite.
- **Production Server**: Gunicorn WSGI.

---

## 🏗️ System Architecture

```text
┌─────────────────────────────────────────────────────────┐
│                    Browser Frontend                     │
│  (HTML5 / Custom CSS / Vanilla JS / Web Speech API)     │
└───────────────────────────┬─────────────────────────────┘
                            │ AJAX HTTP Requests
                            ▼
┌─────────────────────────────────────────────────────────┐
│                    Flask REST API                       │
│  (Auth Blueprint / Chat Blueprint / Conv Blueprint)    │
└─────────────┬─────────────────────────────┬─────────────┘
              │                             │
              ▼                             ▼
┌───────────────────────────┐ ┌───────────────────────────┐
│     SQLAlchemy ORM        │ │    AIService Factory      │
│ (Users/Convs/Messages DB) │ │ (OpenAI / Mock Provider)  │
└───────────────────────────┘ └───────────────────────────┘
```

---

## 🚀 Quick Start & Local Setup

### Prerequisites
- Python 3.11 or higher installed on your computer.
- Git (optional).

### 1. Clone or Download Project
```bash
git clone https://github.com/your-username/ai-chatbot.git
cd ai-chatbot
```

### 2. Create and Activate Virtual Environment
**Windows (PowerShell):**
```powershell
python -m venv venv
venv\Scripts\activate
```

**Linux / macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy the `.env.example` file to `.env`:
```bash
cp .env.example .env
```

Edit `.env` to customize settings:
```env
SECRET_KEY=dev_secret_key_change_in_production_12345
DATABASE_URL=sqlite:///instance/chatbot.db
AI_PROVIDER=openai
OPENAI_API_KEY=your_actual_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini
```

> **Note**: If `OPENAI_API_KEY` is left empty or invalid, the app automatically switches to **Demo Mode (Mock Provider)** so you can test all features immediately!

### 5. Run the Application
```bash
python app.py
```

Open your browser and navigate to:
```text
http://127.0.0.1:5000
```

---

## 🧪 Running Automated Tests

Run the complete Pytest suite to verify authentication, chat processing, conversation history CRUD, and AI provider fallbacks:

```bash
pytest -v
```

---

## 🐳 Docker Container Execution

Build and run using Docker:

```bash
# Build image
docker build -t nexus-ai-chatbot .

# Run container
docker run -d -p 5000:5000 --env-file .env --name chatbot-app nexus-ai-chatbot
```

Access the application at `http://localhost:5000`.

---

## ☁️ Deployment Instructions

### Deploy to Render / Railway / Heroku
1. Push your repository to GitHub.
2. Connect your repo to Render/Railway.
3. Select **Python Environment** and set the Build Command:
   ```bash
   pip install -r requirements.txt
   ```
4. Set the Start Command:
   ```bash
   gunicorn app:app
   ```
5. Add Environment Variables in the platform dashboard (`OPENAI_API_KEY`, `SECRET_KEY`).

---

## 📂 Project Structure

```text
ai-chatbot/
│
├── app.py                     # Main Flask entry point & application factory
├── config.py                  # Environment config & system prompts
├── requirements.txt           # Python package dependencies
├── Procfile                   # Production deployment process file
├── Dockerfile                 # Production Docker image configuration
├── .dockerignore              # Docker file exclusions
├── .env.example               # Template environment configuration
├── .gitignore                 # Git ignore configuration
├── README.md                  # Detailed documentation
│
├── backend/
│   ├── models/                # Database models (User, Conversation, Message)
│   ├── routes/                # REST API endpoints (auth, chat, conversations)
│   ├── services/              # AI service provider abstraction logic
│   └── utils/                 # Security decorators & helper utilities
│
├── templates/                 # Server rendered HTML pages
│   ├── base.html              # Base layout with scripts & headers
│   ├── index.html             # Landing page
│   ├── chat.html              # Chat dashboard UI
│   ├── login.html             # User login page
│   └── signup.html            # User signup page
│
├── static/                    # CSS & JS static assets
│   ├── css/                   # main.css, landing.css, chat.css, auth.css
│   └── js/                    # main.js, chat.js, auth.js
│
└── tests/                     # Automated Pytest suite
    ├── conftest.py
    ├── test_auth.py
    ├── test_chat.py
    └── test_conversations.py
```

---

## 📄 License
This project is open-source under the MIT License. Perfect for college project demonstrations, hackathons, and web application portfolios.
