## ADDED Requirements

### Requirement: Interactive menu
The system SHALL present an interactive menu loop with numbered options and handle invalid input gracefully.

#### Scenario: Display menu
- **WHEN** the app starts
- **THEN** the system SHALL display a menu with options: Add Note, List Notes, View Note, Edit Note, Delete Note, Search Notes, Tags, Stats, History, Exit

#### Scenario: Invalid choice
- **WHEN** user enters an invalid menu option
- **THEN** the system SHALL print "Invalid choice, try again." and re-display the menu

### Requirement: Add Note
The system SHALL prompt for title and content, then create and save a new note.

#### Scenario: Add note with title and content
- **WHEN** user selects Add Note, enters a title and content
- **THEN** the system SHALL create the note, save it, and print "Note saved!"

#### Scenario: Add note with empty content
- **WHEN** user enters empty content
- **THEN** the system SHALL print "Note content cannot be empty." and not create the note

#### Scenario: External editor support
- **WHEN** user enters "e" or "edit" at the content prompt
- **THEN** the system SHALL open $EDITOR (or notepad.exe on Windows) for content composition

### Requirement: List Notes
The system SHALL display all non-archived, non-deleted notes in a numbered list with title, priority indicator, pinned indicator, and tags.

#### Scenario: List notes
- **WHEN** user selects List Notes
- **THEN** the system SHALL display each note as "{index}. {pin} {priority} {title} (tags: {tags})"

#### Scenario: Empty list
- **WHEN** no notes exist
- **THEN** the system SHALL print "No notes found."

### Requirement: View Note
The system SHALL display full details of a single note by index number.

#### Scenario: View note by index
- **WHEN** user selects View Note and enters a valid index
- **THEN** the system SHALL display: title, created_at, updated_at, priority, tags, pinned status, full content

#### Scenario: View nonexistent note
- **WHEN** user enters an invalid index
- **THEN** the system SHALL print "Invalid note number."

### Requirement: Edit Note
The system SHALL allow editing a note's title, content, or tags. Opens external editor for content.

#### Scenario: Edit title
- **WHEN** user selects Edit Note, enters a valid index, then edits the title
- **THEN** the note's title SHALL be updated and saved

#### Scenario: Edit content via external editor
- **WHEN** user edits content
- **THEN** the system SHALL open $EDITOR with current content, read back on exit, and save

#### Scenario: Edit tags
- **WHEN** user edits tags
- **THEN** the system SHALL prompt for comma-separated tags and update

### Requirement: Delete Note
The system SHALL permanently delete a note by index after confirmation.

#### Scenario: Delete with confirmation
- **WHEN** user selects Delete Note and enters a valid index
- **THEN** the system SHALL ask "Are you sure? (y/N)" before deleting

#### Scenario: Cancel deletion
- **WHEN** user answers "n" to confirmation prompt
- **THEN** the system SHALL NOT delete the note

### Requirement: Search Notes
The system SHALL prompt for a search query, execute search, and display ranked results.

#### Scenario: Search and show results
- **WHEN** user selects Search Notes and enters a query
- **THEN** the system SHALL display matching notes with index, relevance score, title preview, and excerpt

#### Scenario: No results
- **WHEN** search returns zero results
- **THEN** the system SHALL print "No matching notes found."

#### Scenario: Search from history
- **WHEN** user enters "history" at the search prompt or selects History option
- **THEN** the system SHALL show recent searches and allow re-executing one by number

### Requirement: Tag management
The system SHALL support listing all tags, renaming a tag across all notes, and deleting a tag from all notes.

#### Scenario: List all tags
- **WHEN** user selects Tags option
- **THEN** the system SHALL display all unique tags with count of notes per tag

#### Scenario: Rename tag
- **WHEN** user renames tag "work" to "office"
- **THEN** all notes with "work" tag SHALL have it replaced with "office"

#### Scenario: Delete tag
- **WHEN** user deletes tag "temp"
- **THEN** "temp" SHALL be removed from all notes' tag lists

### Requirement: Statistics
The system SHALL display statistics about the note collection.

#### Scenario: Show stats
- **WHEN** user selects Stats option
- **THEN** the system SHALL display: total notes, total words, avg words/note, most used tags (top 5), oldest note date, newest note date

### Requirement: Pin/Unpin
The system SHALL allow pinning and unpinning notes. Pinned notes SHALL appear first in listings.

#### Scenario: Pin a note
- **WHEN** user pins a note
- **THEN** the note's pinned field SHALL be set to true

#### Scenario: List shows pinned first
- **WHEN** listing notes
- **THEN** pinned notes SHALL appear before unpinned notes, regardless of creation date

### Requirement: Priority
The system SHALL allow setting priority (none/low/medium/high) on notes with visual indicators in listings.

#### Scenario: Set priority
- **WHEN** user sets priority on a note
- **THEN** the note's priority field SHALL be updated

#### Scenario: Priority visual indicator
- **WHEN** listing notes
- **THEN** high priority SHALL show in red, medium in yellow, low in green (ANSI terminal colors)

### Requirement: Archive/Restore
The system SHALL allow archiving and restoring notes. Archived notes SHALL be hidden from main list and search by default.

#### Scenario: Archive a note
- **WHEN** user archives a note
- **THEN** the note's archived field SHALL be set to true

#### Scenario: Archived notes hidden from list
- **WHEN** listing notes
- **THEN** archived notes SHALL NOT appear

#### Scenario: Show archived notes
- **WHEN** user selects an "Archived" option or passes --archived
- **THEN** archived notes SHALL be displayed

#### Scenario: Restore archived note
- **WHEN** user restores an archived note
- **THEN** the note's archived field SHALL be set to false
