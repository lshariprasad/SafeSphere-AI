"""
SafeSphere AI – PredictAI Module
Accident Risk Prediction using scikit-learn RandomForestClassifier
Features: speed, weather, time_of_day, traffic_density
"""

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler


# ─────────────────────────────────────────────
# 🏋️  SYNTHETIC TRAINING DATA
# Format: [speed (km/h), weather (0=clear,1=rain,2=fog,3=storm),
#          time_hour (0-23), traffic_density (1=low,5=high)]
# Label:  0 = Low Risk | 1 = High Risk
# ─────────────────────────────────────────────
TRAINING_DATA = [
    # Low Risk scenarios
    [30, 0, 10, 1], [40, 0, 11, 2], [50, 0, 14, 2], [35, 0, 9, 1],
    [45, 0, 15, 3], [55, 1, 10, 2], [40, 0, 8, 1],  [50, 0, 13, 2],
    [30, 1, 9, 2],  [45, 0, 16, 3], [35, 0, 7, 1],  [60, 0, 14, 3],
    [40, 1, 11, 2], [50, 0, 12, 2], [55, 0, 15, 3], [45, 0, 10, 2],

    # High Risk scenarios
    [90, 2, 23, 4],  [100, 3, 22, 5], [80, 2, 21, 4], [95, 1, 20, 5],
    [85, 3, 0,  4],  [110, 0, 18, 5], [70, 2, 19, 5], [100, 3, 23, 4],
    [90, 1, 21, 5],  [75, 2, 22, 5],  [80, 3, 1,  4], [95, 0, 17, 5],
    [110, 2, 20, 5], [85, 1, 19, 4],  [70, 3, 23, 5], [90, 2, 0, 5],

    # Medium-High Risk
    [75, 1, 18, 4], [70, 2, 17, 4], [80, 0, 22, 3], [65, 2, 20, 4],
    [75, 1, 21, 5], [85, 0, 19, 4], [70, 3, 16, 3], [80, 2, 23, 4],

    # Medium-Low Risk
    [55, 1, 12, 3], [60, 0, 13, 3], [50, 1, 15, 3], [65, 0, 16, 2],
    [55, 0, 11, 3], [60, 1, 14, 3], [65, 1, 10, 2], [50, 0, 9, 3],
]

LABELS = (
    [0]*16 +   # Low Risk
    [1]*16 +   # High Risk
    [1]*8  +   # Medium-High Risk
    [0]*8      # Medium-Low Risk
)

# ─────────────────────────────────────────────
# 🔧  TRAIN MODEL (one-time on import)
# ─────────────────────────────────────────────
_X = np.array(TRAINING_DATA)
_y = np.array(LABELS)

_scaler = StandardScaler()
_X_scaled = _scaler.fit_transform(_X)

_clf = RandomForestClassifier(
    n_estimators=100,
    max_depth=6,
    random_state=42,
    class_weight="balanced"
)
_clf.fit(_X_scaled, _y)


# ─────────────────────────────────────────────
# 🔮  PREDICTION FUNCTION
# ─────────────────────────────────────────────
def predict_accident_risk(speed: int, weather: int, time_hour: int, traffic_density: int) -> dict:
    """
    Predict accident risk level for given driving conditions.

    Args:
        speed           : Vehicle speed in km/h (0–200)
        weather         : 0=Clear | 1=Rain | 2=Fog | 3=Storm
        time_hour       : Hour of day (0–23)
        traffic_density : 1=Very low | 2=Low | 3=Moderate | 4=High | 5=Extreme

    Returns:
        dict with risk level, probability, message, and recommendations
    """
    # Clamp inputs to valid ranges
    speed           = max(0, min(200, speed))
    weather         = max(0, min(3, weather))
    time_hour       = max(0, min(23, time_hour))
    traffic_density = max(1, min(5, traffic_density))

    features = np.array([[speed, weather, time_hour, traffic_density]])
    features_scaled = _scaler.transform(features)

    prediction   = _clf.predict(features_scaled)[0]
    probabilities = _clf.predict_proba(features_scaled)[0]
    risk_prob    = round(probabilities[1] * 100, 1)

    # Determine risk tier
    if risk_prob >= 70:
        risk_level = "HIGH"
        risk_emoji = "🔴"
        advice = [
            "⚠️ SLOW DOWN immediately to safe speed",
            "🚗 Maintain 3-second following distance",
            "💡 Turn on headlights and hazard lights",
            "📵 Put phone down — zero distractions",
            "🛑 Consider pulling over if conditions worsen"
        ]
    elif risk_prob >= 40:
        risk_level = "MEDIUM"
        risk_emoji = "🟡"
        advice = [
            "🐢 Reduce speed by 15–20 km/h",
            "👀 Stay extra alert for pedestrians",
            "↔️ Keep safe following distance",
            "🔦 Use headlights if visibility is low"
        ]
    else:
        risk_level = "LOW"
        risk_emoji = "🟢"
        advice = [
            "✅ Conditions are relatively safe",
            "📋 Follow traffic rules and speed limits",
            "🔭 Stay alert — conditions can change quickly"
        ]

    # Weather labels
    weather_labels = {0: "Clear ☀️", 1: "Rain 🌧️", 2: "Fog 🌫️", 3: "Storm ⛈️"}
    time_label = "Night 🌙" if (time_hour < 6 or time_hour >= 20) else "Day ☀️"

    message = (
        f"{risk_emoji} **Accident Risk: {risk_level}** ({risk_prob}% probability)\n\n"
        f"📊 **Input Conditions:**\n"
        f"• Speed: {speed} km/h\n"
        f"• Weather: {weather_labels.get(weather, 'Unknown')}\n"
        f"• Time: {time_hour:02d}:00 ({time_label})\n"
        f"• Traffic Density: {'▓' * traffic_density}{'░' * (5 - traffic_density)} ({traffic_density}/5)\n\n"
        f"📌 **Safety Recommendations:**\n"
        + "\n".join(advice)
    )

    return {
        "risk":        risk_level,
        "probability": risk_prob,
        "message":     message,
        "speed":       speed,
        "weather":     weather,
        "time_hour":   time_hour,
        "density":     traffic_density
    }


# ─────────────────────────────────────────────
# 🧪  QUICK TEST
# ─────────────────────────────────────────────
if __name__ == "__main__":
    test_cases = [
        (40, 0, 10, 2, "Normal city driving"),
        (90, 2, 22, 5, "High-speed night rain"),
        (60, 1, 18, 4, "Evening peak rain"),
    ]
    for speed, weather, time_h, density, label in test_cases:
        result = predict_accident_risk(speed, weather, time_h, density)
        print(f"\n[{label}]")
        print(f"  Risk: {result['risk']} | Probability: {result['probability']}%")
