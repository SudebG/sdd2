## ADDED Requirements

### Requirement: Note model
The system SHALL define a Note with fields: id (UUID string), title (string), content (string), tags (list of strings), pinned (bool), archived (bool), priority (one of "none", "low", "medium", "high"), created_at (ISO8601 string), updated_at (ISO8601 string).

#### Scenario: Create note with default values
- **WHEN** a new note is created without specifying optional fields
- **THEN** the note SHALL have id set to a UUID4 string, pinned=false, archived=false, priority="none", tags=[], created_at and updated_at set to current UTC ISO8601, title empty string, content empty string

### Requirement: JSONL storage
The system SHALL store notes in a JSONL file (one JSON object per line, newline-delimited) named `notes.jsonl` in the app directory.

#### Scenario: Write note to file
- **WHEN** a note is created
- **THEN** its JSON representation SHALL be appended as a new line to notes.jsonl

### Requirement: Load all notes
The system SHALL load all notes from notes.jsonl into memory at startup, parsing each line as a JSON object into a Note instance.

#### Scenario: Load existing notes
- **WHEN** the app starts and notes.jsonl exists
- **THEN** all valid JSON lines SHALL be loaded as Note objects

#### Scenario: Load empty file
- **WHEN** the app starts and notes.jsonl does not exist
- **THEN** the system SHALL return an empty list

#### Scenario: Handle corrupt lines
- **WHEN** a line in notes.jsonl is not valid JSON
- **THEN** the system SHALL skip that line and continue loading remaining lines

### Requirement: CRUD operations
The system SHALL support Create, Read, Update, Delete operations on notes identified by UUID.

#### Scenario: Create note
- **WHEN** create(title, content, tags, pinned, archived, priority) is called
- **THEN** a new Note with a unique UUID is returned and persisted to disk

#### Scenario: Read note by UUID
- **WHEN** read(uuid) is called with an existing UUID
- **THEN** the matching Note is returned

#### Scenario: Read note by nonexistent UUID
- **WHEN** read(uuid) is called with a UUID that does not exist
- **THEN** None is returned

#### Scenario: Update note
- **WHEN** update(uuid, fields) is called
- **THEN** the note SHALL have its fields updated, updated_at set to current time, and the file rewritten

#### Scenario: Delete note
- **WHEN** delete(uuid) is called
- **THEN** the note SHALL be removed from the in-memory list and the file rewritten

### Requirement: Atomic file writes
The system SHALL write to a temporary file first, then atomically rename it over the target file to prevent corruption.

#### Scenario: Atomic write on update
- **WHEN** a note is updated
- **THEN** the system SHALL write to notes.jsonl.tmp, then rename to notes.jsonl

### Requirement: Auto-migration from legacy format
On first run, if `notes.txt` exists and `notes.jsonl` does not, the system SHALL convert each line of notes.txt into a Note with generated UUID, current timestamp, and the line as content.

#### Scenario: Migrate existing notes
- **WHEN** the app starts, notes.txt exists, and notes.jsonl does not exist
- **THEN** the system SHALL read each non-empty line, create a Note for each, save to notes.jsonl, and rename notes.txt to notes.txt.bak

#### Scenario: Skip migration when already done
- **WHEN** the app starts and both notes.txt and notes.jsonl exist
- **THEN** the system SHALL use notes.jsonl and leave notes.txt untouched

### Requirement: Search history file
The system SHALL store recent search queries in `~/.note-app/search_history.json` as a JSON array of strings (max 20 entries).

#### Scenario: Save search query
- **WHEN** a search is performed
- **THEN** the query string SHALL be prepended to the search history file, capped at 20 entries

#### Scenario: Load search history
- **WHEN** the search history feature is accessed
- **THEN** the system SHALL read and return the entries from `~/.note-app/search_history.json`
