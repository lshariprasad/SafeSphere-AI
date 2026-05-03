"""
SafeSphere AI – Unified Road Safety Intelligence Platform
Road Safety Hackathon 2026 – BIMSTEC Countries | IIT Madras
Author: Hari Prasad L S | SIMATS EEE
"""

import sqlite3
import json
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import google.generativeai as genai
from models.accident_model import predict_accident_risk

app = Flask(__name__)
CORS(app)

# ─────────────────────────────────────────────
# 🔑  CONFIGURE GEMINI API
# ─────────────────────────────────────────────
GEMINI_API_KEY = "AIzaSyBtk_F1RCkmZDm4pozmq6Qo7FN4no8iZrE"   # ← Replace this
genai.configure(api_key=GEMINI_API_KEY)
gemini_model = genai.GenerativeModel("gemini-1.5-flash")


# ─────────────────────────────────────────────
# 🗄️  DATABASE INITIALISATION
# ─────────────────────────────────────────────
def init_db():
    conn = sqlite3.connect("road_data.db")
    c = conn.cursor()

    # Road issue reports table
    c.execute("""
        CREATE TABLE IF NOT EXISTS road_reports (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            lat         REAL,
            lng         REAL,
            description TEXT,
            issue_type  TEXT DEFAULT 'pothole',
            status      TEXT DEFAULT 'pending',
            timestamp   DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Government spending records table
    c.execute("""
        CREATE TABLE IF NOT EXISTS spending_records (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            project_name TEXT,
            amount       REAL,
            location     TEXT,
            year         INTEGER,
            status       TEXT DEFAULT 'ongoing'
        )
    """)

    # Seed demo spending data (only if table is empty)
    c.execute("SELECT COUNT(*) FROM spending_records")
    if c.fetchone()[0] == 0:
        demo_projects = [
            ("NH-44 4-lane widening",             250000000, "Tamil Nadu",       2024, "completed"),
            ("Pothole repair – Chennai city",       12000000, "Chennai",          2025, "ongoing"),
            ("Flyover – Maduravoyal junction",     180000000, "Chennai",          2024, "completed"),
            ("Smart signals – Coimbatore",          35000000, "Coimbatore",       2025, "ongoing"),
            ("Highway lighting – NH-48",            22000000, "Karnataka",        2024, "completed"),
            ("Road safety barriers – ECR",          18000000, "Chennai",          2025, "planned"),
            ("Bridge repair – Kolkata bypass",      95000000, "West Bengal",      2024, "ongoing"),
            ("Rural road repair – Dhaka region",    45000000, "Bangladesh",       2025, "planned"),
            ("Accident black-spot fix – Colombo",   30000000, "Sri Lanka",        2024, "completed"),
        ]
        c.executemany(
            "INSERT INTO spending_records (project_name, amount, location, year, status) VALUES (?,?,?,?,?)",
            demo_projects
        )

    conn.commit()
    conn.close()

init_db()


# ─────────────────────────────────────────────
# 📚  DRIVELEGAL KNOWLEDGE BASE
# ─────────────────────────────────────────────
TRAFFIC_LAWS = {
    "helmet": {
        "rule": "Helmet is mandatory for all two-wheeler riders and pillion passengers under Motor Vehicles Act Section 129.",
        "fine": "₹1,000 first offence | ₹2,000 repeat offence | Licence suspension possible",
        "states": "Applicable across India. Bangladesh: BDT 500 fine. Sri Lanka: LKR 1,000 fine."
    },
    "speeding": {
        "rule": "Speed limits: City roads 50 km/h | State highways 80 km/h | National highways 100 km/h (cars) / 80 km/h (trucks).",
        "fine": "₹1,000–₹2,000 | Repeat: ₹5,000 + 3-month DL suspension",
        "states": "Stricter in school zones (25 km/h) and hospital zones (30 km/h)."
    },
    "drunk driving": {
        "rule": "BAC limit: 0.03% (30 mg per 100 ml blood). Zero tolerance for commercial drivers.",
        "fine": "First offence: ₹10,000 + 6 months imprisonment | Repeat: ₹15,000 + 2 years imprisonment",
        "states": "All BIMSTEC nations have strict DUI laws."
    },
    "seatbelt": {
        "rule": "Seatbelt mandatory for driver and all passengers (front + rear) under MV Act Section 138(3).",
        "fine": "₹1,000 per person not wearing seatbelt",
        "states": "Applicable nationwide. Children under 4 must use child restraint systems."
    },
    "mobile phone": {
        "rule": "Using mobile phone while driving is prohibited. Hands-free is allowed.",
        "fine": "₹5,000 | Licence suspension for 3 months on repeat",
        "states": "Applies to all vehicles including electric two-wheelers."
    },
    "red light": {
        "rule": "Jumping a red signal is a cognisable offence under MV Act Section 119.",
        "fine": "₹5,000 | Licence suspended for 3 months",
        "states": "Camera-enforced in major cities. Bengaluru, Delhi, Mumbai use AI cameras."
    },
    "overloading": {
        "rule": "Carrying more passengers or load than vehicle's registered capacity is prohibited.",
        "fine": "₹20,000 + ₹2,000 per extra tonne for goods vehicles | ₹5,000 for passenger overloading",
        "states": "Two-wheelers: strictly 2 persons maximum."
    },
    "license": {
        "rule": "Valid driving licence, RC, insurance, and pollution certificate (PUC) mandatory at all times.",
        "fine": "No DL: ₹5,000 | No insurance: ₹2,000 first, ₹4,000 repeat | No RC: ₹5,000",
        "states": "Digital DL via DigiLocker is accepted by traffic police in India."
    },
    "default": {
        "rule": "Always follow traffic signals, lane discipline, and speed limits.",
        "fine": "Fines vary by violation. Consult your state RTO or mParivahan app.",
        "states": "For state-specific rules, visit: https://parivahan.gov.in"
    }
}

def get_traffic_law(query):
    """Match query keywords to traffic law knowledge base."""
    query_lower = query.lower()
    for keyword, data in TRAFFIC_LAWS.items():
        if keyword in query_lower:
            return (
                f"📋 **Rule:** {data['rule']}\n\n"
                f"💰 **Fine:** {data['fine']}\n\n"
                f"🌏 **Regional Info:** {data['states']}"
            )
    return None


# ─────────────────────────────────────────────
# 💸  ROADWATCH — SPENDING SUMMARY
# ─────────────────────────────────────────────
def get_spending_summary(location=None):
    conn = sqlite3.connect("road_data.db")
    c = conn.cursor()
    if location:
        c.execute(
            "SELECT project_name, amount, year, status FROM spending_records WHERE location LIKE ?",
            (f"%{location}%",)
        )
    else:
        c.execute("SELECT project_name, amount, year, status FROM spending_records LIMIT 6")
    rows = c.fetchall()
    conn.close()

    if not rows:
        return "No spending data found for that location. Try: Chennai, Tamil Nadu, Kolkata, Bangladesh, or Sri Lanka."

    result = "📊 **Public Road Spending Records:**\n\n"
    total = 0
    for row in rows:
        name, amount, year, status = row
        total += amount
        status_icon = "✅" if status == "completed" else ("🔄" if status == "ongoing" else "📋")
        result += f"{status_icon} **{name}** — ₹{amount:,.0f} ({year})\n"
    result += f"\n💰 **Total tracked: ₹{total:,.0f}**\n"
    result += "\n_Data is for demonstration. In production, connected to MoRTH open data portal._"
    return result


# ─────────────────────────────────────────────
# 🚨  ROADSOS — EMERGENCY RESPONSE
# ─────────────────────────────────────────────
def generate_sos_response(lat, lng):
    return {
        "status": "EMERGENCY_ACTIVATED",
        "message": (
            "🚨 SOS ALERT SENT!\n\n"
            "📍 Your coordinates have been captured.\n"
            "🚑 Ambulance dispatch: SIMULATED → Nearest hospital notified.\n"
            "👮 Police alert: SIMULATED → Local traffic police informed.\n\n"
            "🩺 **First Aid Steps:**\n"
            "1. Stay calm and move to a safe location\n"
            "2. Check for injuries — do NOT move the injured unless in danger\n"
            "3. Apply firm pressure on bleeding wounds\n"
            "4. Keep the person awake and warm\n"
            "5. Call 108 (Ambulance) or 100 (Police) NOW\n\n"
            "📞 Emergency Numbers:\n"
            "• Ambulance: 108\n"
            "• Police: 100\n"
            "• Fire: 101\n"
            "• National Emergency: 112"
        ),
        "coordinates": {"lat": lat, "lng": lng},
        "nearest_hospital": "General Government Hospital (2.3 km) — SIMULATED",
        "eta": "8 minutes — SIMULATED"
    }


# ─────────────────────────────────────────────
# 🤖  INTENT DETECTION ENGINE
# ─────────────────────────────────────────────
DRIVELEGAL_KEYWORDS = [
    "fine", "law", "rule", "legal", "speed", "helmet", "licence", "license",
    "drunk", "alcohol", "seatbelt", "seat belt", "signal", "red light",
    "mobile", "phone", "overload", "penalty", "violation", "traffic"
]

ROADWATCH_KEYWORDS = [
    "pothole", "road damage", "broken", "spending", "budget", "project",
    "infrastructure", "report", "issue", "bad road", "signal broken",
    "streetlight", "drain", "crack", "government", "money spent"
]

ROADSOS_KEYWORDS = [
    "sos", "emergency", "accident", "crash", "ambulance", "help",
    "injured", "hospital", "police", "hurt", "first aid", "danger"
]

PREDICT_KEYWORDS = [
    "predict", "risk", "zone", "hotspot", "accident prone", "safe to drive",
    "dangerous area", "probability", "forecast"
]

def detect_intent(message):
    msg = message.lower()
    for kw in ROADSOS_KEYWORDS:
        if kw in msg:
            return "roadsos"
    for kw in PREDICT_KEYWORDS:
        if kw in msg:
            return "predict"
    for kw in DRIVELEGAL_KEYWORDS:
        if kw in msg:
            return "drivelegal"
    for kw in ROADWATCH_KEYWORDS:
        if kw in msg:
            return "roadwatch"
    return "general"


# ─────────────────────────────────────────────
# 🔌  API ROUTES
# ─────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    """Main chatbot endpoint — routes to correct module or Gemini fallback."""
    data = request.get_json()
    user_msg = data.get("message", "").strip()
    location  = data.get("location", "India")

    if not user_msg:
        return jsonify({"reply": "Please type your question about road safety."})

    intent = detect_intent(user_msg)

    # ── DriveLegal
    if intent == "drivelegal":
        law_response = get_traffic_law(user_msg)
        if law_response:
            return jsonify({"reply": law_response, "module": "DriveLegal"})
        # Gemini fallback for unknown legal query
        prompt = (
            f"You are a road safety legal assistant for BIMSTEC countries. "
            f"The user is at location: {location}. "
            f"Answer this traffic law question concisely with relevant fines and rules: {user_msg}"
        )
        try:
            resp = gemini_model.generate_content(prompt)
            return jsonify({"reply": resp.text, "module": "DriveLegal (AI)"})
        except Exception:
            return jsonify({"reply": "⚠️ AI unavailable. Please check: parivahan.gov.in for traffic laws.", "module": "DriveLegal"})

    # ── RoadWatch
    if intent == "roadwatch":
        spending_location = None
        for word in ["chennai", "mumbai", "delhi", "bangalore", "kolkata", "bengaluru",
                     "tamil nadu", "west bengal", "karnataka", "coimbatore",
                     "bangladesh", "sri lanka", "nepal", "myanmar", "thailand"]:
            if word in user_msg.lower():
                spending_location = word
                break
        reply = get_spending_summary(spending_location)
        return jsonify({"reply": reply, "module": "RoadWatch"})

    # ── PredictAI
    if intent == "predict":
        try:
            speed   = int(data.get("speed", 60))
            weather = int(data.get("weather", 1))
            time_h  = int(data.get("time_hour", 14))
            density = int(data.get("traffic_density", 3))
        except (ValueError, TypeError):
            speed, weather, time_h, density = 60, 1, 14, 3

        result = predict_accident_risk(speed, weather, time_h, density)
        return jsonify({"reply": result["message"], "risk": result["risk"], "module": "PredictAI"})

    # ── General Gemini fallback
    system_prompt = (
        "You are SafeSphere AI, a road safety assistant for BIMSTEC countries. "
        "Answer ONLY road safety related questions (traffic laws, road conditions, emergency, accidents). "
        "If the question is unrelated to road safety, politely redirect to road safety topics. "
        "Keep answers concise, clear, and helpful."
    )
    try:
        full_prompt = f"{system_prompt}\n\nUser (location: {location}): {user_msg}"
        resp = gemini_model.generate_content(full_prompt)
        return jsonify({"reply": resp.text, "module": "SafeSphere AI"})
    except Exception as e:
        return jsonify({
            "reply": "⚠️ I'm having trouble connecting to AI right now. Please try again. For emergencies, call 112.",
            "module": "SafeSphere AI"
        })


@app.route("/api/sos", methods=["POST"])
def sos():
    """Emergency SOS endpoint — captures location and simulates dispatch."""
    data = request.get_json()
    lat = data.get("lat", 13.0827)
    lng = data.get("lng", 80.2707)

    # Log SOS as a road report
    conn = sqlite3.connect("road_data.db")
    c = conn.cursor()
    c.execute(
        "INSERT INTO road_reports (lat, lng, description, issue_type, status) VALUES (?,?,?,?,?)",
        (lat, lng, "🚨 SOS Emergency Alert", "sos", "active")
    )
    conn.commit()
    conn.close()

    return jsonify(generate_sos_response(lat, lng))


@app.route("/api/report", methods=["POST"])
def submit_report():
    """RoadWatch — submit a road issue report."""
    data = request.get_json()
    lat         = data.get("lat")
    lng         = data.get("lng")
    description = data.get("description", "Road issue reported")
    issue_type  = data.get("issue_type", "pothole")

    if not lat or not lng:
        return jsonify({"status": "error", "message": "Location required."})

    conn = sqlite3.connect("road_data.db")
    c = conn.cursor()
    c.execute(
        "INSERT INTO road_reports (lat, lng, description, issue_type) VALUES (?,?,?,?)",
        (lat, lng, description, issue_type)
    )
    report_id = c.lastrowid
    conn.commit()
    conn.close()

    return jsonify({
        "status":    "success",
        "report_id": report_id,
        "message":   f"✅ Report #{report_id} submitted! Authorities will be notified within 24 hours."
    })


@app.route("/api/reports", methods=["GET"])
def get_reports():
    """Fetch all road reports for the map."""
    conn = sqlite3.connect("road_data.db")
    c = conn.cursor()
    c.execute("SELECT lat, lng, description, issue_type, status, timestamp FROM road_reports ORDER BY timestamp DESC")
    rows = c.fetchall()
    conn.close()

    reports = [
        {
            "lat":         r[0],
            "lng":         r[1],
            "description": r[2],
            "type":        r[3],
            "status":      r[4],
            "time":        r[5]
        }
        for r in rows
    ]
    return jsonify(reports)


@app.route("/api/predict", methods=["POST"])
def predict():
    """PredictAI — accident risk prediction endpoint."""
    data    = request.get_json()
    speed   = int(data.get("speed", 60))
    weather = int(data.get("weather", 1))
    time_h  = int(data.get("time_hour", 14))
    density = int(data.get("traffic_density", 3))

    result = predict_accident_risk(speed, weather, time_h, density)
    return jsonify(result)


@app.route("/api/spending", methods=["GET"])
def get_spending():
    """Return all public spending records."""
    location = request.args.get("location", None)
    conn = sqlite3.connect("road_data.db")
    c = conn.cursor()
    if location:
        c.execute(
            "SELECT project_name, amount, location, year, status FROM spending_records WHERE location LIKE ?",
            (f"%{location}%",)
        )
    else:
        c.execute("SELECT project_name, amount, location, year, status FROM spending_records")
    rows = c.fetchall()
    conn.close()

    records = [
        {"name": r[0], "amount": r[1], "location": r[2], "year": r[3], "status": r[4]}
        for r in rows
    ]
    return jsonify(records)


# ─────────────────────────────────────────────
# 🚀  RUN
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("🛡️  SafeSphere AI starting at http://localhost:5000")
    app.run(debug=True, host="0.0.0.0", port=5000)
