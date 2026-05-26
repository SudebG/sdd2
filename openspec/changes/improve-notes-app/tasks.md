## 1. Project Setup & Module Structure

- [ ] 1.1 Create `note-app/` package directory with `__main__.py` entry point
- [ ] 1.2 Create `note-app/models.py` with Note dataclass and JSON serialization
- [ ] 1.3 Create `note-app/storage.py` with JSONL read/write and CRUD operations
- [ ] 1.4 Create `note-app/search.py` with tokenizer, stemmer, query parser, TF-IDF ranker
- [ ] 1.5 Create `note-app/cli.py` with interactive menu loop and command dispatch
- [ ] 1.6 Create `note-app/config.py` for paths (config dir, search history, notes file)

## 2. Models Layer

- [ ] 2.1 Implement Note dataclass with all fields (id, title, content, tags, pinned, archived, priority, created_at, updated_at)
- [ ] 2.2 Implement `from_dict()` and `to_dict()` serialization methods
- [ ] 2.3 Implement UUID generation for new notes
- [ ] 2.4 Implement timestamp generation (ISO8601 UTC) for created_at and updated_at

## 3. Storage Layer

- [ ] 3.1 Implement config paths: NOTES_FILE (notes.jsonl), SEARCH_HISTORY_FILE (~/.note-app/search_history.json)
- [ ] 3.2 Implement `load_all()` — read JSONL file, parse lines, return list of Notes
- [ ] 3.3 Implement `save(note)` — append single Note as JSON line
- [ ] 3.4 Implement `rewrite_all(notes)` — atomic write via temp file + rename
- [ ] 3.5 Implement `create(title, content, tags, pinned, archived, priority)` — build Note, save, return
- [ ] 3.6 Implement `get_by_id(uuid)` — find Note by UUID in memory
- [ ] 3.7 Implement `update(uuid, fields)` — update fields, set updated_at, rewrite
- [ ] 3.8 Implement `delete(uuid)` — remove from list, rewrite
- [ ] 3.9 Implement `get_all()` — return all non-archived notes sorted (pinned first, then by created_at desc)
- [ ] 3.10 Implement `get_archived()` — return archived notes
- [ ] 3.11 Implement auto-migration: detect notes.txt, convert to JSONL, rename legacy file

## 4. Search Engine

- [ ] 4.1 Implement tokenizer: split on whitespace/punctuation, lowercase, remove empty strings
- [ ] 4.2 Implement stop word set and filter
- [ ] 4.3 Implement Porter stemmer algorithm
- [ ] 4.4 Implement TF-IDF computation: term frequency per note × inverse document frequency
- [ ] 4.5 Implement boolean query parser: handle AND (space), OR, NOT (- prefix)
- [ ] 4.6 Implement `search(query, notes)` — parse query, tokenize+stem, compute scores, sort, return ranked results with scores

## 5. CLI Interface

- [ ] 5.1 Implement main menu loop with numbered options
- [ ] 5.2 Implement Add Note flow: prompt title, prompt content (with external editor option), save
- [ ] 5.3 Implement List Notes: display numbered list with pin/priority/tags indicators
- [ ] 5.4 Implement View Note: show full note details by index
- [ ] 5.5 Implement Edit Note: select by index, edit title/content/tags with external editor for content
- [ ] 5.6 Implement Delete Note: select by index, confirm, delete
- [ ] 5.7 Implement Search: prompt query, execute search, display ranked results with excerpt
- [ ] 5.8 Implement Tags submenu: list tags with counts, rename tag, delete tag
- [ ] 5.9 Implement Pin/Unpin: toggle pinned status on a note
- [ ] 5.10 Implement Priority submenu: set priority (none/low/medium/high) on a note
- [ ] 5.11 Implement Archive/Restore: archive a note, show archived list, restore from archive
- [ ] 5.12 Implement Statistics: compute and display note stats
- [ ] 5.13 Implement Search History: show recent searches, re-execute by number
- [ ] 5.14 Implement ANSI color support for priority indicators in listings

## 6. Testing

- [ ] 6.1 Test Note model serialization roundtrip
- [ ] 6.2 Test storage CRUD operations with a temp file
- [ ] 6.3 Test auto-migration from notes.txt to notes.jsonl
- [ ] 6.4 Test tokenizer, stop word removal, and stemming
- [ ] 6.5 Test search with AND, OR, NOT queries
- [ ] 6.6 Test TF-IDF ranking (multiple notes, different scores)
- [ ] 6.7 Test search history file read/write
- [ ] 6.8 Run the app end-to-end and verify all menu options work

## 7. Cleanup

- [ ] 7.1 Remove the old monolithic `note app` file (or keep as reference, noting it's replaced)
- [ ] 7.2 Add a shebang line and make the package runnable via `python -m note-app`
- [ ] 7.3 Verify no external dependencies are imported
