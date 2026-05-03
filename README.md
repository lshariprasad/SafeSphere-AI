# SafeSphere AI 🛡️🚦
### Unified Road Safety Intelligence Platform
**Road Safety Hackathon 2026 – BIMSTEC Countries | IIT Madras**
**Theme: AI in Road Safety**

---

## 🚨 Problem Statement
India records over **1.5 lakh road deaths annually** — the highest in the world.
- **78%** of accidents are caused by driver fault (overspeeding, drunk driving)
- **67%** of accidents occur between 9 AM – 9 PM (peak hours)
- Emergency response is **delayed** due to lack of real-time coordination
- Road infrastructure issues go **unreported** for months
- Citizens have **no single unified platform** to access laws, report issues, or get help

---

## 💡 Our Solution: SafeSphere AI
A **single AI-powered ecosystem** that combines three tools:

| Module | Function |
|---|---|
| 🔵 **DriveLegal** | AI chatbot for location-specific traffic laws & fine schedules |
| 🟡 **RoadWatch** | Citizen road issue reporting + public spending transparency |
| 🔴 **RoadSOS** | Emergency alert system with GPS + first-aid guidance |
| 🟢 **PredictAI** | ML-based accident zone prediction (our differentiator) |

---

## ✨ Features
- 🤖 **AI Chatbot** powered by Google Gemini API — understands natural language queries about traffic laws in multiple BIMSTEC languages
- 🗺️ **Live Map** (Leaflet.js) showing reported road issues as pins
- 🚨 **One-tap SOS Button** — captures GPS and simulates emergency dispatch
- 📊 **Public Spending Dashboard** — transparency on road project budgets
- 🧠 **Accident Prediction Engine** — ML model using speed, weather, time, traffic density
- 📸 **Issue Reporting** — submit potholes, broken signals with geotag
- 💾 **SQLite Database** — stores reports and spending data locally

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.10+, Flask, SQLite |
| AI / NLP | Google Gemini API (gemini-1.5-flash) |
| ML Model | scikit-learn (RandomForestClassifier) |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Maps | Leaflet.js + OpenStreetMap |
| Database | SQLite (road_data.db) |

---

## 📁 File Structure
```
SafeSphere_AI/
├── app.py                    # Main Flask backend
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── road_data.db              # SQLite DB (auto-created on first run)
├── templates/
│   └── index.html            # Full frontend UI
├── models/
│   └── accident_model.py     # ML accident prediction module
├── docs/
│   └── assumptions.txt       # Assumptions and limitations
```

---

## ⚙️ Setup Instructions

### Step 1 — Clone / Unzip
```bash
cd SafeSphere_AI
```

### Step 2 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 3 — Get a FREE Gemini API Key
1. Go to: https://aistudio.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key

### Step 4 — Set your API key
Open `app.py` and replace on line 12:
```python
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY_HERE"
```

### Step 5 — Run the app
```bash
python app.py
```

### Step 6 — Open in browser
```
http://localhost:5000
```

---

## 📊 Impact
- ⚡ Reduces emergency response time via instant SOS
- 📚 Educates 1.4 billion+ citizens on traffic laws
- 🗺️ Creates crowdsourced road quality database
- 🔮 Predicts accident hotspots to enable preventive action
- 🌏 Scalable across all 7 BIMSTEC nations (India, Bangladesh, Sri Lanka, Myanmar, Nepal, Bhutan, Thailand)

---

## 🔮 Future Scope
- Integration with government road authority APIs
- Real-time traffic data feeds (Google Maps/HERE)
- WhatsApp bot integration for wider reach
- YOLOv8 for automated pothole detection from images
- National SOS API integration (108 ambulance network)

---

## 👨‍💻 Team
**Hari Prasad L S** | B.E. Electrical & Electronics Engineering
SIMATS Saveetha School of Engineering, Chennai

---

## 📄 Submission Note
This project was built for the **Road Safety Hackathon 2026 – BIMSTEC Countries**, organized by CoERS, RBG Labs, IIT Madras. All code is original.
