import os
import tempfile
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from .storage import Storage
from .search import SearchEngine
from .models import PRIORITY_LEVELS


class Colors:
    RED = "\033[91m"
    YELLOW = "\033[93m"
    GREEN = "\033[92m"
    CYAN = "\033[96m"
    MAGENTA = "\033[95m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RESET = "\033[0m"


def _color_priority(p: str) -> str:
    return {
        "high": f"{Colors.RED}●{Colors.RESET}",
        "medium": f"{Colors.YELLOW}●{Colors.RESET}",
        "low": f"{Colors.GREEN}●{Colors.RESET}",
        "none": "○",
    }.get(p, "○")


def _open_editor(initial: str = "") -> str:
    editor = os.environ.get("EDITOR", "notepad.exe" if os.name == "nt" else "nano")
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write(initial)
        tmp_path = f.name
    try:
        subprocess.run([editor, tmp_path], check=True)
        with open(tmp_path, "r", encoding="utf-8") as f:
            content = f.read()
        return content
    except (subprocess.CalledProcessError, FileNotFoundError, OSError):
        print(f"Could not open editor '{editor}'. Please install it or set $EDITOR.")
        return initial
    finally:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass


class CLI:
    def __init__(self):
        self._storage = Storage()
        self._search = SearchEngine(self._storage._notes)
        self._storage.start_autosave()

    def _rebuild_search(self):
        self._search = SearchEngine(self._storage._notes)

    def _format_note_line(self, idx: int, note) -> str:
        pin = f"{Colors.BOLD}★{Colors.RESET}" if note.pinned else " "
        pri = _color_priority(note.priority)
        title = note.title if note.title else "(no title)"
        tags = f"[{', '.join(note.tags)}]" if note.tags else ""
        cat = f" {Colors.MAGENTA}{note.category}{Colors.RESET}" if note.category else ""
        return f"{idx:3}. {pin} {pri} {Colors.CYAN}{title}{Colors.RESET}{cat} {Colors.DIM}{tags}{Colors.RESET}"

    def run(self):
        while True:
            print(f"\n{Colors.BOLD}─── Note App ───{Colors.RESET}")
            print("1.  Add Note")
            print("2.  List Notes")
            print("3.  View Note")
            print("4.  Edit Note")
            print("5.  Delete Note (to Trash)")
            print("6.  Search Notes")
            print("7.  Tags")
            print("8.  Pin/Unpin")
            print("9.  Set Priority")
            print("10. Archive/Restore")
            print("11. Category")
            print("12. Export")
            print("13. Import")
            print("14. Trash")
            print("15. Statistics")
            print("16. Search History")
            print("17. Batch Operations")
            print("0.  Exit")
            choice = input(f"\n{Colors.BOLD}Choose:{Colors.RESET} ").strip()

            handlers = {
                "1": self._add_note,
                "2": self._list_notes,
                "3": self._view_note,
                "4": self._edit_note,
                "5": self._delete_note,
                "6": self._search_notes,
                "7": self._tag_menu,
                "8": self._toggle_pin,
                "9": self._set_priority,
                "10": self._archive_menu,
                "11": self._category_menu,
                "12": self._export_menu,
                "13": self._import_menu,
                "14": self._trash_menu,
                "15": self._show_stats,
                "16": self._search_history,
                "17": self._batch_menu,
                "0": lambda: None,
            }
            handler = handlers.get(choice)
            if handler is None:
                print("Invalid choice, try again.")
                continue
            if choice == "0":
                self._storage.stop_autosave()
                break
            handler()

    def _add_note(self):
        title = input("Title: ").strip()
        cat = input("Category: ").strip()
        print("Content (or type 'e' to open editor, empty line to finish):")
        line = input().strip()
        if line.lower() == "e":
            content = _open_editor()
        else:
            lines = [line]
            while True:
                line = input()
                if not line:
                    break
                lines.append(line)
            content = "\n".join(lines)
        if not content.strip():
            print("Note content cannot be empty.")
            return
        tags_str = input("Tags (comma-separated): ").strip()
        tags = [t.strip() for t in tags_str.split(",") if t.strip()] if tags_str else []
        self._storage.create(title=title, content=content, tags=tags, category=cat)
        self._rebuild_search()
        print("Note saved!")

    def _list_notes(self):
        notes = self._storage.get_all()
        if not notes:
            print("No notes found.")
            return
        print(f"\n{Colors.BOLD}Your Notes:{Colors.RESET}")
        for idx, note in enumerate(notes, start=1):
            print(self._format_note_line(idx, note))

    def _view_note(self):
        notes = self._storage.get_all()
        if not notes:
            print("No notes found.")
            return
        try:
            idx = int(input("Note number: ").strip())
            note = self._storage.get_by_index(idx - 1)
        except (ValueError, IndexError, TypeError):
            print("Invalid note number.")
            return
        if note is None:
            print("Invalid note number.")
            return
        print(f"\n{Colors.BOLD}{note.title or '(no title)'}{Colors.RESET}")
        print(f"ID:       {Colors.DIM}{note.id}{Colors.RESET}")
        print(f"Created:  {note.created_at}")
        print(f"Updated:  {note.updated_at}")
        print(f"Priority: {_color_priority(note.priority)} {note.priority}")
        print(f"Pinned:   {'Yes' if note.pinned else 'No'}")
        if note.category:
            print(f"Category: {note.category}")
        if note.tags:
            print(f"Tags:     {', '.join(note.tags)}")
        links = self._search.extract_links(note.content)
        if links:
            print(f"Links:    {', '.join(links)}")
        backlinks = self._search.find_backlinks(note.id)
        if backlinks:
            bl_str = ", ".join(f"{Colors.CYAN}{n.title}{Colors.RESET}" for n in backlinks)
            print(f"Backlinks: {bl_str}")
        print(f"\n{Colors.DIM}{note.content}{Colors.RESET}")

    def _edit_note(self):
        notes = self._storage.get_all()
        if not notes:
            print("No notes found.")
            return
        try:
            idx = int(input("Note number to edit: ").strip())
            note = self._storage.get_by_index(idx - 1)
        except (ValueError, IndexError, TypeError):
            print("Invalid note number.")
            return
        if note is None:
            print("Invalid note number.")
            return
        print(f"Editing: {note.title or '(no title)'}")
        new_title = input(f"Title [{note.title}]: ").strip()
        if new_title:
            note.title = new_title
        new_cat = input(f"Category [{note.category}]: ").strip()
        if new_cat:
            note.category = new_cat
        print("Edit content? (y/N/e for editor): ", end="")
        edit_choice = input().strip().lower()
        if edit_choice == "y":
            print("Enter new content (empty line to finish):")
            lines = []
            while True:
                line = input()
                if not line:
                    break
                lines.append(line)
            if lines:
                note.content = "\n".join(lines)
        elif edit_choice == "e":
            note.content = _open_editor(note.content)
        tags_str = input(f"Tags [{', '.join(note.tags)}]: ").strip()
        if tags_str:
            note.tags = [t.strip() for t in tags_str.split(",") if t.strip()]
        self._storage.update(note.id, title=note.title, content=note.content,
                             tags=note.tags, category=note.category)
        self._rebuild_search()
        print("Note updated!")

    def _delete_note(self):
        notes = self._storage.get_all()
        if not notes:
            print("No notes found.")
            return
        try:
            idx = int(input("Note number to delete: ").strip())
            note = self._storage.get_by_index(idx - 1)
        except (ValueError, IndexError, TypeError):
            print("Invalid note number.")
            return
        if note is None:
            print("Invalid note number.")
            return
        confirm = input(f"Move '{note.title or '(no title)'}' to Trash? (y/N): ").strip().lower()
        if confirm == "y":
            self._storage.delete(note.id)
            self._rebuild_search()
            print("Note moved to Trash (auto-purge after 30 days).")

    def _search_notes(self):
        query = input("Search query (or 'history'): ").strip()
        if not query:
            return
        if query.lower() == "history":
            self._search_history()
            return
        results = self._search.search(query)
        if not results:
            print("No matching notes found.")
            return
        self._storage.save_search_history(query)
        print(f"\n{Colors.BOLD}Results:{Colors.RESET}")
        for idx, (note, score) in enumerate(results[:50], start=1):
            excerpt = note.content[:80].replace("\n", " ") if note.content else ""
            if len(note.content) > 80:
                excerpt += "..."
            pin = "★" if note.pinned else " "
            title = note.title if note.title else "(no title)"
            cat = f" ({note.category})" if note.category else ""
            print(f"{idx:3}. {pin} [{score:.2f}] {Colors.CYAN}{title}{Colors.RESET}{cat}")
            if excerpt:
                print(f"      {Colors.DIM}{excerpt}{Colors.RESET}")

    def _tag_menu(self):
        tags = self._storage.all_tags()
        if not tags:
            print("No tags found.")
            return
        print(f"\n{Colors.BOLD}Tags:{Colors.RESET}")
        for tag, count in tags.items():
            print(f"  {tag} ({count})")
        print("\n1. Rename tag")
        print("2. Delete tag")
        print("0. Back")
        choice = input("Choose: ").strip()
        if choice == "1":
            old = input("Tag to rename: ").strip()
            if old not in tags:
                print(f"Tag '{old}' not found.")
                return
            new = input("New name: ").strip()
            if not new:
                print("Name cannot be empty.")
                return
            self._storage.rename_tag(old, new)
            self._rebuild_search()
            print(f"Tag '{old}' renamed to '{new}'.")
        elif choice == "2":
            tag = input("Tag to delete: ").strip()
            if tag not in tags:
                print(f"Tag '{tag}' not found.")
                return
            confirm = input(f"Remove '{tag}' from all notes? (y/N): ").strip().lower()
            if confirm == "y":
                self._storage.delete_tag(tag)
                self._rebuild_search()
                print(f"Tag '{tag}' removed from all notes.")

    def _toggle_pin(self):
        notes = self._storage.get_all()
        if not notes:
            print("No notes found.")
            return
        try:
            idx = int(input("Note number to toggle pin: ").strip())
            note = self._storage.get_by_index(idx - 1)
        except (ValueError, IndexError, TypeError):
            print("Invalid note number.")
            return
        if note is None:
            print("Invalid note number.")
            return
        new_pin = not note.pinned
        self._storage.update(note.id, pinned=new_pin)
        self._rebuild_search()
        print(f"Note {'pinned' if new_pin else 'unpinned'}.")

    def _set_priority(self):
        notes = self._storage.get_all()
        if not notes:
            print("No notes found.")
            return
        try:
            idx = int(input("Note number: ").strip())
            note = self._storage.get_by_index(idx - 1)
        except (ValueError, IndexError, TypeError):
            print("Invalid note number.")
            return
        if note is None:
            print("Invalid note number.")
            return
        print("Priority levels: none, low, medium, high")
        pri = input(f"Priority [{note.priority}]: ").strip().lower()
        if pri in PRIORITY_LEVELS:
            self._storage.update(note.id, priority=pri)
            self._rebuild_search()
            print(f"Priority set to '{pri}'.")
        elif pri:
            print(f"Invalid priority. Choose from: {', '.join(PRIORITY_LEVELS)}")

    def _archive_menu(self):
        print("\n1. Archive a note")
        print("2. Show archived notes")
        print("3. Restore a note")
        print("0. Back")
        choice = input("Choose: ").strip()
        if choice == "1":
            notes = self._storage.get_all()
            if not notes:
                print("No notes found.")
                return
            try:
                idx = int(input("Note number to archive: ").strip())
                note = self._storage.get_by_index(idx - 1)
            except (ValueError, IndexError, TypeError):
                print("Invalid note number.")
                return
            if note is None:
                print("Invalid note number.")
                return
            self._storage.update(note.id, archived=True)
            self._rebuild_search()
            print("Note archived.")
        elif choice == "2":
            archived = self._storage.get_archived()
            if not archived:
                print("No archived notes.")
                return
            print(f"\n{Colors.BOLD}Archived Notes:{Colors.RESET}")
            for idx, note in enumerate(archived, start=1):
                print(self._format_note_line(idx, note))
        elif choice == "3":
            archived = self._storage.get_archived()
            if not archived:
                print("No archived notes.")
                return
            for idx, note in enumerate(archived, start=1):
                print(self._format_note_line(idx, note))
            try:
                idx = int(input("Note number to restore: ").strip())
                note = archived[idx - 1]
            except (ValueError, IndexError, TypeError):
                print("Invalid note number.")
                return
            self._storage.update(note.id, archived=False)
            self._rebuild_search()
            print("Note restored.")

    def _category_menu(self):
        print("\n1. Filter notes by category")
        print("2. List all categories")
        print("3. Rename category")
        print("0. Back")
        choice = input("Choose: ").strip()
        if choice == "1":
            cat = input("Category name: ").strip()
            notes = self._storage.get_all(category=cat)
            if not notes:
                print(f"No notes in category '{cat}'.")
                return
            print(f"\n{Colors.BOLD}Notes in '{cat}':{Colors.RESET}")
            for idx, note in enumerate(notes, start=1):
                print(self._format_note_line(idx, note))
        elif choice == "2":
            cats = self._storage.get_categories()
            if not cats:
                print("No categories found.")
                return
            print(f"\n{Colors.BOLD}Categories:{Colors.RESET}")
            for cat, count in cats.items():
                print(f"  {cat} ({count})")
        elif choice == "3":
            old = input("Current category name: ").strip()
            cats = self._storage.get_categories()
            if old not in cats:
                print(f"Category '{old}' not found.")
                return
            new = input("New category name: ").strip()
            if not new:
                print("Name cannot be empty.")
                return
            for note in self._storage._notes:
                if note.category == old:
                    note.category = new
                    note.updated_at = datetime.now(timezone.utc).isoformat()
            self._storage._rewrite_file()
            self._rebuild_search()
            print(f"Category '{old}' renamed to '{new}'.")

    def _export_menu(self):
        notes = self._storage.get_all()
        if not notes:
            print("No notes to export.")
            return
        print("\n1. Export as JSON (single file)")
        print("2. Export as CSV (single file)")
        print("3. Export as Markdown (single file)")
        print("4. Export as Markdown (one file per note)")
        print("0. Back")
        choice = input("Choose: ").strip()
        if choice == "1":
            data = self._storage.export_json(notes)
            Path("notes_export.json").write_text(data, encoding="utf-8")
            print(f"Exported {len(notes)} notes to notes_export.json")
        elif choice == "2":
            data = self._storage.export_csv(notes)
            Path("notes_export.csv").write_text(data, encoding="utf-8")
            print(f"Exported {len(notes)} notes to notes_export.csv")
        elif choice == "3":
            data = self._storage.export_markdown(notes, per_file=False)
            Path("notes_export.md").write_text(data, encoding="utf-8")
            print(f"Exported {len(notes)} notes to notes_export.md")
        elif choice == "4":
            msg = self._storage.export_markdown(notes, per_file=True, output_dir="notes_export")
            print(msg)

    def _import_menu(self):
        print("\n1. Import from JSONL file")
        print("2. Import from Markdown files")
        print("0. Back")
        choice = input("Choose: ").strip()
        if choice == "1":
            path = input("Path to .jsonl file: ").strip()
            if not Path(path).exists():
                print("File not found.")
                return
            count = self._storage.import_jsonl(path)
            self._rebuild_search()
            print(f"Imported {count} notes.")
        elif choice == "2":
            path = input("Path to .md file or directory: ").strip()
            if not Path(path).exists():
                print("Path not found.")
                return
            count = self._storage.import_markdown(path)
            self._rebuild_search()
            print(f"Imported {count} notes.")

    def _trash_menu(self):
        print("\n1. View trash")
        print("2. Restore from trash")
        print("3. Empty trash (older than 30 days)")
        print("4. Permanently delete everything in trash")
        print("0. Back")
        choice = input("Choose: ").strip()
        if choice == "1":
            trashed = self._storage.get_trash()
            if not trashed:
                print("Trash is empty.")
                return
            print(f"\n{Colors.BOLD}Trash:{Colors.RESET}")
            for idx, note in enumerate(trashed, start=1):
                print(f"{idx:3}. {Colors.DIM}{note.title or '(no title)'}{Colors.RESET}")
        elif choice == "2":
            trashed = self._storage.get_trash()
            if not trashed:
                print("Trash is empty.")
                return
            for idx, note in enumerate(trashed, start=1):
                print(f"{idx:3}. {note.title or '(no title)'}")
            try:
                idx = int(input("Note number to restore: ").strip())
                note = trashed[idx - 1]
            except (ValueError, IndexError, TypeError):
                print("Invalid note number.")
                return
            self._storage.restore(note.id)
            self._rebuild_search()
            print("Note restored.")
        elif choice == "3":
            removed = self._storage.empty_trash()
            self._rebuild_search()
            print(f"Removed {removed} old trashed notes.")
        elif choice == "4":
            trashed = self._storage.get_trash()
            if not trashed:
                print("Trash is empty.")
                return
            confirm = input(f"Permanently delete {len(trashed)} trashed notes? (y/N): ").strip().lower()
            if confirm == "y":
                for n in trashed:
                    self._storage._notes.remove(n)
                self._storage._rewrite_file()
                self._rebuild_search()
                print(f"Permanently deleted {len(trashed)} notes.")

    def _show_stats(self):
        stats = self._storage.get_stats()
        print(f"\n{Colors.BOLD}Statistics:{Colors.RESET}")
        print(f"  Total notes:   {stats['total_notes']}")
        print(f"  Total words:   {stats['total_words']}")
        print(f"  Avg words/note: {stats['avg_words']}")
        if stats["top_tags"]:
            tag_str = ', '.join(f'{t} ({stats["tag_counts"][t]})' for t in stats['top_tags'])
            print(f"  Top tags:      {tag_str}")
        if stats["oldest"]:
            print(f"  Oldest note:   {stats['oldest']}")
        if stats["newest"]:
            print(f"  Newest note:   {stats['newest']}")
        if stats["trashed"]:
            print(f"  In trash:      {stats['trashed']}")

    def _search_history(self):
        history = self._storage.get_search_history()
        if not history:
            print("No search history.")
            return
        print(f"\n{Colors.BOLD}Search History:{Colors.RESET}")
        for idx, q in enumerate(history[:20], start=1):
            print(f"  {idx}. {q}")
        try:
            sel = input("Number to re-run (or 0): ").strip()
            if sel and sel != "0":
                idx = int(sel) - 1
                if 0 <= idx < len(history):
                    results = self._search.search(history[idx])
                    if not results:
                        print("No matching notes found.")
                        return
                    print(f"\n{Colors.BOLD}Results:{Colors.RESET}")
                    for ridx, (note, score) in enumerate(results[:50], start=1):
                        excerpt = note.content[:80].replace("\n", " ") if note.content else ""
                        if len(note.content) > 80:
                            excerpt += "..."
                        pin = "★" if note.pinned else " "
                        title = note.title if note.title else "(no title)"
                        print(f"{ridx:3}. {pin} [{score:.2f}] {Colors.CYAN}{title}{Colors.RESET}")
                        if excerpt:
                            print(f"      {Colors.DIM}{excerpt}{Colors.RESET}")
        except (ValueError, IndexError):
            pass

    def _batch_menu(self):
        print("\n1. Batch: set tag on search results")
        print("2. Batch: set tag on all notes in a category")
        print("3. Batch: delete search results")
        print("4. Batch: delete all notes in a category")
        print("5. Batch: set priority on search results")
        print("6. Batch: export search results")
        print("0. Back")
        choice = input("Choose: ").strip()

        target_ids = []
        label = ""

        if choice == "1":
            query = input("Search query: ").strip()
            if not query:
                return
            results = self._search.search(query)
            target_ids = [n.id for n, _ in results]
            label = f"{len(results)} notes matching '{query}'"
            if not target_ids:
                print("No matching notes.")
                return
            tag = input(f"Tag to add to {label}: ").strip()
            if not tag:
                return
            count = self._storage.batch_tag(target_ids, tag)
            self._rebuild_search()
            print(f"Tagged {count} notes with '{tag}'.")

        elif choice == "2":
            cat = input("Category name: ").strip()
            notes = self._storage.get_all(category=cat)
            target_ids = [n.id for n in notes]
            label = f"{len(notes)} notes in '{cat}'"
            if not target_ids:
                print("No notes found.")
                return
            tag = input(f"Tag to add to {label}: ").strip()
            if not tag:
                return
            count = self._storage.batch_tag(target_ids, tag)
            self._rebuild_search()
            print(f"Tagged {count} notes with '{tag}'.")

        elif choice == "3":
            query = input("Search query: ").strip()
            if not query:
                return
            results = self._search.search(query)
            target_ids = [n.id for n, _ in results]
            label = f"{len(results)} notes matching '{query}'"
            if not target_ids:
                print("No matching notes.")
                return
            confirm = input(f"Move {label} to trash? (y/N): ").strip().lower()
            if confirm == "y":
                count = self._storage.batch_delete(target_ids)
                self._rebuild_search()
                print(f"Trashed {count} notes.")

        elif choice == "4":
            cat = input("Category name: ").strip()
            notes = self._storage.get_all(category=cat)
            target_ids = [n.id for n in notes]
            label = f"{len(notes)} notes in '{cat}'"
            if not target_ids:
                print("No notes found.")
                return
            confirm = input(f"Move {label} to trash? (y/N): ").strip().lower()
            if confirm == "y":
                count = self._storage.batch_delete(target_ids)
                self._rebuild_search()
                print(f"Trashed {count} notes.")

        elif choice == "5":
            query = input("Search query: ").strip()
            if not query:
                return
            results = self._search.search(query)
            target_ids = [n.id for n, _ in results]
            label = f"{len(results)} notes matching '{query}'"
            if not target_ids:
                print("No matching notes.")
                return
            print("Priority: none, low, medium, high")
            pri = input(f"Set priority for {label}: ").strip().lower()
            if pri not in ("none", "low", "medium", "high"):
                print("Invalid priority.")
                return
            count = self._storage.batch_set_priority(target_ids, pri)
            self._rebuild_search()
            print(f"Set priority to '{pri}' on {count} notes.")

        elif choice == "6":
            query = input("Search query: ").strip()
            if not query:
                return
            results = self._search.search(query)
            target_notes = [n for n, _ in results]
            label = f"{len(target_notes)} notes matching '{query}'"
            if not target_notes:
                print("No matching notes.")
                return
            print(f"\nExport {label}:")
            print("1. Export as JSON")
            print("2. Export as CSV")
            print("3. Export as Markdown (single file)")
            fmt = input("Choose: ").strip()
            filename = input("Output filename (or empty for default): ").strip()
            if fmt == "1":
                data = self._storage.export_json(target_notes)
                Path(filename or "batch_export.json").write_text(data, encoding="utf-8")
            elif fmt == "2":
                data = self._storage.export_csv(target_notes)
                Path(filename or "batch_export.csv").write_text(data, encoding="utf-8")
            elif fmt == "3":
                data = self._storage.export_markdown(target_notes)
                Path(filename or "batch_export.md").write_text(data, encoding="utf-8")
            else:
                print("Invalid choice.")
                return
            print(f"Exported {len(target_notes)} notes.")
