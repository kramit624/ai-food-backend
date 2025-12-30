
# 🍽️ AI Food Ingredient Analysis Backend

This is the **FastAPI backend** for the **AI Food Ingredient Analysis App**.  
It powers text, image, and voice-based ingredient analysis with structured, child-safe, and health-aware responses.

---

## 🚀 Features

- 🧠 **AI-powered ingredient analysis**
- 📝 Text-based food & health questions
- 📸 Image-based ingredient extraction
- 🎤 Voice input support (converted to text)
- 💬 ChatGPT-like multi-conversation chat history
- 🔐 JWT-based authentication
- 🗂️ MongoDB / Local DB support (configurable)
- ⚡ FastAPI + async architecture

---

## 📁 Project Structure

```
FOOD-AI-APP-BACKEND/
│
├── app.py                 # FastAPI app entry point
├── requirements.txt       # Python dependencies
├── Procfile               # Deployment config (Railway/Render)
├── .env                   # Environment variables (ignored in git)
│
├── routes/                # API routes
│   ├── auth.py
│   ├── chat.py
│   ├── image.py
│   └── conversations.py
│
├── services/              # Core business logic
│   ├── ai_pipeline.py
│   ├── image_extraction.py
│   └── voice_processing.py
│
├── models/                # Pydantic & DB models
├── database/              # Local database (ignored in git)
├── utils/                 # Helper utilities
└── env/                   # Virtual environment (ignored in git)
```

---

## 🛠️ Tech Stack

- **Backend**: FastAPI
- **AI / LLM**: Groq / OpenAI (configurable)
- **Database**: MongoDB / SQLite (dev)
- **Auth**: JWT
- **Image Processing**: OCR / Vision APIs
- **Voice**: Speech-to-text (frontend-assisted)
- **Deployment**: Railway / Render

---

## 🔐 Environment Variables

Create a `.env` file in the root directory:

```env
OPENAI_API_KEY=your_api_key_here
GROQ_API_KEY=your_groq_key_here
JWT_SECRET=your_jwt_secret
DATABASE_URL=your_database_url
```

> ⚠️ Never commit `.env` to GitHub.

---

## ▶️ Run Locally

### 1️⃣ Create virtual environment

```bash
python -m venv env
source env/bin/activate  # Windows: env\Scripts\activate
```

### 2️⃣ Install dependencies

```bash
pip install -r requirements.txt
```

### 3️⃣ Start the server

```bash
uvicorn app:app --reload
```

Server will run at:
```
http://127.0.0.1:8000
```

API Docs:
```
http://127.0.0.1:8000/docs
```

---

## 📡 Key API Endpoints

| Method | Endpoint | Description |
|------|---------|------------|
| POST | `/api/auth/login` | User login |
| POST | `/api/chat` | Chat with AI |
| GET | `/api/conversations` | List conversations |
| GET | `/api/messages/{id}` | Get chat messages |
| POST | `/api/image/extract-ingredients` | Image ingredient extraction |

---

## 🚀 Deployment (Railway)

1. Push backend to GitHub
2. Create new Railway project
3. Connect GitHub repo
4. Add environment variables
5. Set start command:

```bash
uvicorn app:app --host 0.0.0.0 --port $PORT
```

Done ✅

---

## 📱 Frontend Integration

- React Native (Expo)
- Supports:
  - Text input
  - Camera images
  - Voice recording
- Backend handles all AI logic & persistence

---

## 🧪 Testing

You can test APIs using:
- Swagger UI (`/docs`)
- Postman
- Custom `test_api.py` scripts

---

## 🙌 Author

**Amit Sharma**  
AI / ML Engineer  
Hackathon Project – 2025

---

## ⭐ Notes

- This project is designed for **hackathons**
- Child-safe, non-medical, informational responses only
- Easily extendable to nutrition scoring, allergens, or doctor-mode

---

