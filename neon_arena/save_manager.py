import json
from pathlib import Path

from .config import SAVE_FILE, SETTINGS_FILE


class SaveManager:
    def __init__(self):
        self.save_path = Path(SAVE_FILE)
        self.settings_path = Path(SETTINGS_FILE)
        self.data = {
            "best_score": 0,
            "highscores": [],
            "achievements": {},
        }
        self.settings = {
            "volume": 0.35,
            "fullscreen": False,
            "fps_limit": 60,
        }
        self.load()

    def load(self):
        self.data.update(self._read_json(self.save_path, {}))
        self.settings.update(self._read_json(self.settings_path, {}))

    def _read_json(self, path, fallback):
        try:
            if path.exists():
                with path.open("r", encoding="utf-8") as file:
                    return json.load(file)
        except (OSError, json.JSONDecodeError):
            return fallback
        return fallback

    def save(self):
        self._write_json(self.save_path, self.data)
        self._write_json(self.settings_path, self.settings)

    def _write_json(self, path, payload):
        try:
            with path.open("w", encoding="utf-8") as file:
                json.dump(payload, file, indent=2, ensure_ascii=False)
        except OSError:
            pass

    def submit_score(self, score, wave):
        self.data["best_score"] = max(self.data.get("best_score", 0), score)
        highscores = self.data.setdefault("highscores", [])
        highscores.append({"score": score, "wave": wave})
        highscores.sort(key=lambda row: row["score"], reverse=True)
        del highscores[8:]
        self.save()

    def unlock(self, key):
        if not self.data.setdefault("achievements", {}).get(key):
            self.data["achievements"][key] = True
            self.save()
            return True
        return False
