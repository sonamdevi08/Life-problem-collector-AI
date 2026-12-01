# Life Problem Collector AI

Ek full-stack web app jahan users apni daily-life problems (transport, health,
education, agriculture, etc.) submit karte hain, aur Python-based AI/ML unhe
automatically categorize, sentiment-analyze aur severity-detect karta hai.

## 🧰 Tech Stack

**Backend (Python):**
- Flask - REST API
- SQLAlchemy + SQLite - database
- bcrypt + PyJWT - authentication (password hashing + token-based sessions)
- scikit-learn - TF-IDF + Naive Bayes classifier (problem category prediction)
- VADER (vaderSentiment) - sentiment analysis
- pandas + matplotlib - data analytics & chart generation
- pytest - unit tests

**Frontend:**
- HTML, CSS, JavaScript (fetch API se backend se baat karta hai)
- SheetJS (xlsx), jsPDF - Excel/PDF export

## 📂 Project Structure

```
life-problem-collector-ai/
├── backend/
│   ├── app.py              # Main Flask app (all API routes)
│   ├── models.py           # SQLAlchemy models (User, Problem, Category)
│   ├── auth.py              # bcrypt hashing + JWT tokens
│   ├── ai_module.py         # ML category classifier + sentiment analysis
│   ├── analytics.py         # pandas/matplotlib chart generation
│   ├── train_model.py       # trains the scikit-learn classifier
│   ├── requirements.txt
│   ├── Procfile             # for deployment (Render/Railway/Heroku)
│   ├── data/train_data.csv  # training dataset for the AI classifier
│   ├── model/                # trained model files land here after training
│   ├── uploads/               # uploaded problem photos
│   └── tests/test_app.py     # pytest tests
└── frontend/
    └── index.html            # the UI (same design as original mockup)
```

## 🚀 Setup & Run

```bash
cd backend
pip install -r requirements.txt

# Step 1: train the AI category classifier (run once)
python train_model.py

# Step 2: start the backend server
python app.py
```

Backend chalega `http://localhost:5000` par.

Ab `frontend/index.html` ko seedhe browser mein khol lo (double-click, ya
VS Code ke "Live Server" extension se). Register karo, login karo, aur
problems submit karna shuru karo.

## ✅ Run Tests

```bash
cd backend
pytest
```

## ☁️ Deploy

`backend/Procfile` already Render/Railway/Heroku ke liye ready hai
(`gunicorn app:app`). Deploy karte waqt:
1. `SECRET_KEY` environment variable set karo (JWT ke liye).
2. `model/` folder ke files bhi deploy hone chahiye (ya deploy hote waqt
   `python train_model.py` chala do).
3. Frontend ke `API_BASE` constant ko apne deployed backend URL se update
   kar do.

## 📝 Resume Points (example)

- Built a full-stack problem-reporting platform with Flask REST API and
  SQLite database.
- Implemented a scikit-learn TF-IDF + Naive Bayes text classifier to
  auto-categorize user-submitted problems into 10 categories.
- Integrated VADER sentiment analysis and regex-based severity/frequency
  detection for real-time NLP analysis of user input.
- Added JWT-based authentication with bcrypt password hashing.
- Built a pandas + matplotlib analytics pipeline generating on-demand
  charts (category distribution, sentiment trends, time-series).
- Wrote automated tests with pytest and prepared the project for
  deployment (Procfile, gunicorn).
