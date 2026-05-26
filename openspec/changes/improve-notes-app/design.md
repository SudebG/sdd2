## Context

A single-file Python CLI note app with plain-text flat file storage. No update, delete, search, or organization features exist. The codebase has no modular structure.

## Goals / Non-Goals

**Goals:**
- Modular architecture with clear separation (models, storage, search, CLI)
- JSONL storage with full CRUD (create, read, update, delete by UUID)
- In-memory full-text search with tokenization, stemming, TF-IDF ranking, boolean operators
- Rich CLI: tags, pin, archive, priority, statistics, search history, external editor
- Auto-migration from legacy `notes.txt` to `notes.jsonl`
- Zero external dependencies (pure Python stdlib)

**Non-Goals:**
- No web server or API
- No GUI or frontend
- No database server (SQLite/PostgreSQL)
- No multi-user or auth
- No Git-based versioning (Phase 3 may revisit)

## Decisions

1. **JSONL over SQLite**: JSONL is append-friendly, human-readable, and requires zero setup. Each line is a self-contained JSON object. Load-all-into-memory is acceptable for CLI note volumes (<10K notes). Chosen over SQLite to keep dependency-free.

2. **UUID over auto-increment IDs**: UUIDs allow offline-safe creation, no collision risk, and survive file rewrites. Trade-off: slightly larger storage, not human-friendly. CLI uses index numbers (1-based) derived from sorted list for interactive use, UUIDs internally.

3. **In-memory search over FTS**: Since all notes are already loaded into memory, search runs over the in-memory list. Porter stemmer implemented in ~20 lines of pure Python. TF-IDF scoring uses term frequency within note × inverse document frequency across all notes.

4. **Porter stemmer over external lib**: The Porter algorithm is simple (~20 lines), well-documented, and avoids any dependency. Adequate for English text in a CLI note app.

5. **Rewrite-on-mutate over append-only**: For update/delete, the entire JSONL file is rewritten. JSONL is append-friendly for creates, but updates/deletes require rewriting. Acceptable for note-scale datasets.

6. **External editor via `$EDITOR`**: When editing a note, write content to a temp file, open `$EDITOR` (or notepad.exe on Windows), read back on editor exit. Standard CLI pattern.

7. **Config dir at `~/.note-app/`**: Home directory location for search history and future config files. Follows XDG convention (on Unix) with fallback to `%USERPROFILE%` on Windows.

## Risks / Trade-offs

- **[Performance] In-memory load for all notes**: Becomes slow at 50K+ notes. → Mitigation: Acceptable for CLI note app. If needed, add lazy loading or SQLite migration later.
- **[Data loss] Rewrite on every mutation**: System crash during file write could corrupt `notes.jsonl`. → Mitigation: Write to a temp file first, then atomic rename over the original.
- **[Locking] Single-user only**: No concurrent write protection. → Mitigation: Not needed for a single-user CLI tool.
- **[Portability] `$EDITOR` on Windows**: Notepad doesn't support Unix line endings. → Mitigation: Use `notepad.exe` fallback on Windows, configure `$EDITOR` for power users.
