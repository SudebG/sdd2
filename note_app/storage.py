import json
import shutil
import tempfile
import threading
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Optional

from .config import NOTES_FILE, LEGACY_FILE, SEARCH_HISTORY_FILE, CONFIG_DIR, MAX_SEARCH_HISTORY, TRASH_AUTO_PURGE_DAYS
from .models import Note, _uuid, _now


class Storage:
    def __init__(self):
        self._notes: list[Note] = []
        self._load()

    def _load(self):
        self._maybe_migrate()
        if not NOTES_FILE.exists():
            self._notes = []
            return
        notes = []
        with NOTES_FILE.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    data = json.loads(line)
                    notes.append(Note.from_dict(data))
                except json.JSONDecodeError:
                    continue
        self._notes = notes
        self._auto_purge_trash()

    def _auto_purge_trash(self):
        cutoff = datetime.now(timezone.utc) - timedelta(days=TRASH_AUTO_PURGE_DAYS)
        cutoff_str = cutoff.isoformat()
        before = len(self._notes)
        self._notes = [
            n for n in self._notes
            if n.deleted_at is None or n.deleted_at >= cutoff_str
        ]
        if len(self._notes) < before:
            self._rewrite_file()

    def _maybe_migrate(self):
        if LEGACY_FILE.exists() and not NOTES_FILE.exists():
            print("Migrating notes.txt to notes.jsonl...")
            with LEGACY_FILE.open("r", encoding="utf-8") as f:
                lines = [l.rstrip("\n\r") for l in f if l.strip()]
            for line in lines:
                note = Note(content=line)
                self._append_to_file(note)
            LEGACY_FILE.rename(LEGACY_FILE.with_suffix(".txt.bak"))
            print(f"Migrated {len(lines)} notes. Old file saved as notes.txt.bak")

    def _append_to_file(self, note: Note):
        with NOTES_FILE.open("a", encoding="utf-8") as f:
            f.write(json.dumps(note.to_dict(), ensure_ascii=False) + "\n")

    def _rewrite_file(self):
        fd, tmp_path = tempfile.mkstemp(suffix=".jsonl", dir=NOTES_FILE.parent)
        try:
            with open(fd, "w", encoding="utf-8") as f:
                for note in self._notes:
                    f.write(json.dumps(note.to_dict(), ensure_ascii=False) + "\n")
            shutil.move(tmp_path, str(NOTES_FILE))
        except Exception:
            Path(tmp_path).unlink(missing_ok=True)
            raise
        self._autosave_dirty = False

    def start_autosave(self, interval: int = 30):
        self._autosave_interval = interval
        self._autosave_stop = threading.Event()
        self._autosave_dirty = False

        def _loop():
            while not self._autosave_stop.is_set():
                self._autosave_stop.wait(interval)
                if self._autosave_dirty:
                    self._rewrite_file()

        t = threading.Thread(target=_loop, daemon=True)
        t.start()

    def stop_autosave(self):
        if hasattr(self, '_autosave_stop'):
            self._autosave_stop.set()
        if self._autosave_dirty:
            self._rewrite_file()

    def _mark_dirty(self):
        self._autosave_dirty = True

    def create(self, title: str = "", content: str = "", tags: list[str] = None,
               category: str = "", pinned: bool = False, archived: bool = False,
               priority: str = "none") -> Note:
        note = Note(title=title, content=content, tags=tags or [],
                    category=category, pinned=pinned, archived=archived,
                    priority=priority)
        self._notes.append(note)
        self._append_to_file(note)
        return note

    def get_by_id(self, note_id: str) -> Optional[Note]:
        for note in self._notes:
            if note.id == note_id:
                return note
        return None

    def get_by_index(self, index: int) -> Optional[Note]:
        visible = self.get_all()
        if 0 <= index < len(visible):
            return visible[index]
        return None

    def get_all(self, category: str = None):
        visible = [n for n in self._notes if not n.archived and n.deleted_at is None]
        if category:
            visible = [n for n in visible if n.category == category]
        by_date = sorted(visible, key=lambda n: n.created_at, reverse=True)
        return sorted(by_date, key=lambda n: 0 if n.pinned else 1)

    def get_archived(self):
        return [n for n in self._notes if n.archived and n.deleted_at is None]

    def get_trash(self):
        return [n for n in self._notes if n.deleted_at is not None]

    def update(self, note_id: str, **kwargs) -> Optional[Note]:
        note = self.get_by_id(note_id)
        if note is None:
            return None
        note.update(**kwargs)
        self._rewrite_file()
        return note

    def delete(self, note_id: str) -> bool:
        note = self.get_by_id(note_id)
        if note is None:
            return False
        note.deleted_at = datetime.now(timezone.utc).isoformat()
        note.updated_at = note.deleted_at
        self._rewrite_file()
        return True

    def restore(self, note_id: str) -> bool:
        note = self.get_by_id(note_id)
        if note is None or note.deleted_at is None:
            return False
        note.deleted_at = None
        note.updated_at = datetime.now(timezone.utc).isoformat()
        self._rewrite_file()
        return True

    def empty_trash(self, days: int = TRASH_AUTO_PURGE_DAYS):
        cutoff = datetime.now(timezone.utc) - timedelta(days=days)
        cutoff_str = cutoff.isoformat()
        before = len(self._notes)
        self._notes = [
            n for n in self._notes
            if n.deleted_at is None or n.deleted_at >= cutoff_str
        ]
        self._rewrite_file()
        return before - len(self._notes)

    def all_tags(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for note in self._notes:
            if note.archived or note.deleted_at is not None:
                continue
            for tag in note.tags:
                counts[tag] = counts.get(tag, 0) + 1
        return dict(sorted(counts.items(), key=lambda x: -x[1]))

    def rename_tag(self, old: str, new: str):
        changed = False
        for note in self._notes:
            if old in note.tags:
                note.tags = [new if t == old else t for t in note.tags]
                note.updated_at = datetime.now(timezone.utc).isoformat()
                changed = True
        if changed:
            self._rewrite_file()

    def delete_tag(self, tag: str):
        changed = False
        for note in self._notes:
            if tag in note.tags:
                note.tags = [t for t in note.tags if t != tag]
                note.updated_at = datetime.now(timezone.utc).isoformat()
                changed = True
        if changed:
            self._rewrite_file()

    def get_categories(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for note in self._notes:
            if note.deleted_at is not None:
                continue
            if note.category:
                counts[note.category] = counts.get(note.category, 0) + 1
        return dict(sorted(counts.items(), key=lambda x: -x[1]))

    def get_stats(self):
        active = [n for n in self._notes if n.deleted_at is None]
        total = len(active)
        words = sum(len(n.content.split()) + len(n.title.split()) for n in active)
        tags = self.all_tags()
        dates = [n.created_at for n in active]
        trashed = len(self._notes) - total
        return {
            "total_notes": total,
            "total_words": words,
            "avg_words": round(words / total, 1) if total else 0,
            "top_tags": list(tags.keys())[:5],
            "tag_counts": tags,
            "oldest": min(dates) if dates else None,
            "newest": max(dates) if dates else None,
            "trashed": trashed,
        }

    def get_search_history(self) -> list[str]:
        if not SEARCH_HISTORY_FILE.exists():
            return []
        try:
            with SEARCH_HISTORY_FILE.open("r", encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            return []

    def save_search_history(self, query: str):
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        history = self.get_search_history()
        history = [query] + [h for h in history if h != query]
        history = history[:MAX_SEARCH_HISTORY]
        with SEARCH_HISTORY_FILE.open("w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False)

    def export_json(self, notes: list[Note]) -> str:
        return json.dumps([n.to_dict() for n in notes], ensure_ascii=False, indent=2)

    def export_csv(self, notes: list[Note]) -> str:
        lines = ["id,title,content,tags,category,pinned,priority,created_at,updated_at"]
        for n in notes:
            content_escaped = n.content.replace('"', '""')
            title_escaped = n.title.replace('"', '""')
            tags_str = ";".join(n.tags)
            lines.append(
                f'"{n.id}","{title_escaped}","{content_escaped}","{tags_str}",'
                f'"{n.category}","{n.pinned}","{n.priority}","{n.created_at}","{n.updated_at}"'
            )
        return "\n".join(lines)

    def export_markdown(self, notes: list[Note], per_file: bool = False, output_dir: str = None) -> str:
        if per_file:
            out = Path(output_dir or "export")
            out.mkdir(parents=True, exist_ok=True)
            for n in notes:
                safe = "".join(c if c.isalnum() or c in " _-" else "_" for c in n.title)[:60] or "untitled"
                content = f"# {n.title}\n\n{n.content}\n"
                if n.tags:
                    content += f"\n\nTags: {', '.join(n.tags)}"
                (out / f"{safe}.md").write_text(content, encoding="utf-8")
            return f"Exported {len(notes)} notes to {out}/"
        else:
            parts = []
            for n in notes:
                parts.append(f"# {n.title}\n\n{n.content}\n---\n")
            return "\n".join(parts)

    def batch_tag(self, note_ids: list[str], tag: str) -> int:
        count = 0
        for nid in note_ids:
            note = self.get_by_id(nid)
            if note and tag not in note.tags:
                note.tags.append(tag)
                note.updated_at = datetime.now(timezone.utc).isoformat()
                count += 1
        if count:
            self._rewrite_file()
        return count

    def batch_delete(self, note_ids: list[str]) -> int:
        count = 0
        now = datetime.now(timezone.utc).isoformat()
        for nid in note_ids:
            note = self.get_by_id(nid)
            if note and note.deleted_at is None:
                note.deleted_at = now
                note.updated_at = now
                count += 1
        if count:
            self._rewrite_file()
        return count

    def batch_set_priority(self, note_ids: list[str], priority: str) -> int:
        count = 0
        for nid in note_ids:
            note = self.get_by_id(nid)
            if note and note.deleted_at is None and priority in ("none", "low", "medium", "high"):
                note.priority = priority
                note.updated_at = datetime.now(timezone.utc).isoformat()
                count += 1
        if count:
            self._rewrite_file()
        return count

    def import_jsonl(self, filepath: str) -> int:
        count = 0
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    data = json.loads(line)
                    note = Note.from_dict(data)
                    note.id = _uuid()
                    note.created_at = _now()
                    note.updated_at = _now()
                    self._notes.append(note)
                    self._append_to_file(note)
                    count += 1
                except json.JSONDecodeError:
                    continue
        return count

    def import_markdown(self, filepath: str) -> int:
        p = Path(filepath)
        count = 0
        if p.is_dir():
            for f in sorted(p.iterdir()):
                if f.suffix.lower() in (".md", ".markdown", ".txt"):
                    count += self._import_single_md(f)
        elif p.is_file():
            count = self._import_single_md(p)
        return count

    def _import_single_md(self, path: Path) -> int:
        try:
            text = path.read_text(encoding="utf-8").strip()
        except Exception:
            return 0
        if not text:
            return 0
        title = path.stem
        content = text
        lines = text.split("\n", 1)
        if lines[0].startswith("# "):
            title = lines[0][2:].strip()
            content = lines[1].strip() if len(lines) > 1 else ""
        note = Note(title=title, content=content)
        self._notes.append(note)
        self._append_to_file(note)
        return 1
