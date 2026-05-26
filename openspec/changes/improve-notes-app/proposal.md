## Why

The current note app is a 28-line CLI script with no update, delete, or search. Notes are unstructured plain text with no IDs, timestamps, or metadata. This change transforms it into a usable personal knowledge tool with full CRUD, full-text search, and rich organization features.

## What Changes

- **Structured storage**: Migrate from `notes.txt` to JSONL (JSON per line) with unique IDs, title, content, tags, pinned, priority, archive, and timestamps
- **Full CRUD**: Add Update and Delete operations
- **Full-text search**: In-memory tokenization, stemming, TF-IDF ranking, AND/OR/NOT boolean queries
- **Rich CLI**: Tags, pin, archive, priority, statistics, search history
- **Modular architecture**: Split into `models.py`, `storage.py`, `search.py`, `cli.py`, `commands/`
- **Auto-migration**: Convert existing `notes.txt` to `notes.jsonl` on first run

## Capabilities

### New Capabilities
- `notes-storage`: JSONL-based persistence with CRUD, migration, search history file
- `notes-search`: Full-text search engine with tokenization, Porter stemming, TF-IDF ranking, boolean operators
- `notes-cli`: Interactive CLI with commands for CRUD, tags, pin, archive, priority, stats, external editor

### Modified Capabilities
None

## Impact

- Single 28-line file → multi-module structure (~400-500 lines)
- Storage file changes from `notes.txt` to `notes.jsonl`
- Runtime state file at `~/.note-app/search_history.json`
- No new external dependencies (pure Python stdlib)
