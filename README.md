# 📰 NewsApp – Personalized & Modern News Aggregator

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-2.x-black?logo=flask)
![JavaScript](https://img.shields.io/badge/JavaScript-ES6-yellow?logo=javascript)
![jQuery](https://img.shields.io/badge/jQuery-3.x-blue?logo=jquery)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5-purple?logo=bootstrap)
![spaCy](https://img.shields.io/badge/spaCy-NLP-brightgreen?logo=spacy)
![GNews API](https://img.shields.io/badge/GNews-API-orange?logo=google)

A sleek and modern news aggregator built with **Flask**, **Bootstrap**, and **jQuery**, powered by the **GNews API**.  
It features **personalized recommendations** using **NLP-based interest extraction** from liked articles.

---

## ✨ Features

- 🌍 **General News Feed** – Browse trending headlines across categories.
- 🔍 **Search** – Find news articles with keyword search.
- ❤️ **Like & Save Articles** – Store favorite articles in your profile.
- 🧠 **NLP-Based Interests** – Automatically extract richer interests using [spaCy](https://spacy.io/) from your liked articles.
- 🗞 **Personalized Feed** – News tailored to your interests & location.
- 📱 **Responsive UI** – Clean and modern interface with Bootstrap 5.
- 🛡 **Google OAuth Support** – Sign up and log in with your Google account.
- 🚨 **Error Handling Page** – Friendly “We’ll be back soon” page for API downtime.

---

## 🛠 Tech Stack

- **Backend:** Flask (Python)
- **Frontend:** HTML5, CSS3, Bootstrap 5, jQuery
- **API:** [GNews API](https://gnews.io/)
- **Database:** SQLite (default) or any SQLAlchemy-supported DB
- **NLP:** spaCy `en_core_web_sm` model
- **Auth:** Flask-Login, Google OAuth

---

## 📦 Installation

### 1️⃣ Clone the repository
```bash
git clone https://github.com/yourusername/newsapp.git
cd newsapp
```

### 2️⃣ Create and activate a virtual environment
```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```

### 3️⃣ Install dependencies
```bash
pip install -r requirements.txt
```

### 4️⃣ Install spaCy model
```bash
python -m spacy download en_core_web_sm
```

### 5️⃣ Set environment variables
Create a .env file in the project root:
```env
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your_secret_key
GNEWS_API_KEY=your_gnews_api_key
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
```

### 6️⃣ Run the application
```bash
python app.py
```
The app will be available at: http://127.0.0.1:5000/

### 📷 Screenshots
🏠 Home Page
(Insert screenshot here)

❤️ Liked Articles & Profile
(Insert screenshot here)

### 🚀 Roadmap For Future
 - Dark mode support
 - Live search suggestions
 - Infinite scroll for news feed

 Push notifications for trending topics

