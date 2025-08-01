# metrics.py
import os, json
from datetime import datetime
from config import HIGHSCORE_FILE

METRICS_FILE = "metrics.json"

def _load():
    if os.path.exists(METRICS_FILE):
        with open(METRICS_FILE, 'r') as f:
            return json.load(f)
    return []

def _save(data):
    with open(METRICS_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def record_session(profile, steps, distance, score):
    """
    Guarda una sesión de juego.
    profile: 'player' o perfil de IA.
    steps: número de movimientos hasta morir.
    distance: distancia recorrida (mism steps aquí).
    score: puntuación obtenida.
    """
    data = _load()
    data.append({
        "timestamp": datetime.now().isoformat(),
        "profile": profile,
        "steps": steps,
        "distance": distance,
        "score": score
    })
    _save(data)

def get_stats(profile=None):
    """
    Retorna estadísticas agregadas:
      - partidas jugadas
      - promedio de steps
      - promedio de distance
      - promedio de score
    Si profile es None, todas las sesiones.
    """
    data = _load()
    if profile:
        data = [d for d in data if d["profile"] == profile]
    cnt = len(data)
    if cnt == 0:
        return {"played": 0, "avg_steps": 0, "avg_distance": 0, "avg_score": 0}
    s_steps = sum(d["steps"] for d in data)
    s_dist  = sum(d["distance"] for d in data)
    s_score = sum(d["score"] for d in data)
    return {
        "played": cnt,
        "avg_steps": s_steps / cnt,
        "avg_distance": s_dist / cnt,
        "avg_score": s_score / cnt
    }

def get_history(profile=None):
    """
    Retorna la lista de dicts de sesiones (para graficar).
    """
    data = _load()
    if profile:
        data = [d for d in data if d["profile"] == profile]
    return data
