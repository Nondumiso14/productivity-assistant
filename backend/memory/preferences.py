import json
import os

PREFERENCES_FILE = "backend/database/preferences.json"

def load_preferences(user_id: str) -> dict:
    if not os.path.exists(PREFERENCES_FILE):
        return {}
    with open(PREFERENCES_FILE, "r") as f:
        all_preferences = json.load(f)
    return all_preferences.get(user_id, {})

def save_preferences_to_file(user_id: str, preferences: dict):
    all_preferences = {}
    if os.path.exists(PREFERENCES_FILE):
        with open(PREFERENCES_FILE, "r") as f:
            all_preferences = json.load(f)
    all_preferences[user_id] = preferences
    with open(PREFERENCES_FILE, "w") as f:
        json.dump(all_preferences, f, indent=2)