import os
from pathlib import Path

_data_dir = Path(os.environ.get("NOTE_APP_DATA_DIR", Path(__file__).resolve().parent))

NOTES_FILE = _data_dir / "notes.jsonl"
LEGACY_FILE = _data_dir / "notes.txt"

if os.name == "nt":
    CONFIG_DIR = Path(os.environ.get("USERPROFILE", "")) / ".note-app"
else:
    CONFIG_DIR = Path(os.environ.get("HOME", "")) / ".note-app"

SEARCH_HISTORY_FILE = CONFIG_DIR / "search_history.json"
MAX_SEARCH_HISTORY = 20
TRASH_AUTO_PURGE_DAYS = 30
