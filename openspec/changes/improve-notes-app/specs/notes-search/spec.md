## ADDED Requirements

### Requirement: Full-text search
The system SHALL search notes by matching against both title and content fields.

#### Scenario: Basic search
- **WHEN** search("keyword") is called
- **THEN** the system SHALL return all notes where "keyword" appears in title or content (case-insensitive)

### Requirement: Tokenization
The system SHALL tokenize text by splitting on whitespace and punctuation, converting to lowercase.

#### Scenario: Tokenize text
- **WHEN** text "Hello, World! How are you?" is tokenized
- **THEN** the result SHALL be ["hello", "world", "how", "are", "you"]

### Requirement: Stop word removal
The system SHALL remove common English stop words ("the", "a", "an", "is", "are", "was", "were", "be", "been", "being", "have", "has", "had", "do", "does", "did", "will", "would", "can", "could", "may", "might", "shall", "should", "to", "of", "in", "for", "on", "with", "at", "by", "from", "as", "into", "through", "during", "before", "after", "above", "below", "between", "out", "off", "over", "under", "again", "further", "then", "once", "here", "there", "when", "where", "why", "how", "all", "each", "every", "both", "few", "more", "most", "other", "some", "such", "no", "nor", "not", "only", "own", "same", "so", "than", "too", "very", "just", "also", "and", "but", "or", "if", "because", "until", "while", "about") from search queries and indexed text.

#### Scenario: Stop words filtered
- **WHEN** searching for "the meaning of life"
- **THEN** the search SHALL effectively query for "meaning life" (stop words removed)

### Requirement: Porter stemming
The system SHALL apply the Porter stemming algorithm to reduce words to their root form during both indexing and search.

#### Scenario: Stemmed search
- **WHEN** searching for "running"
- **THEN** notes containing "run", "runs", "running", "ran" SHALL also match

### Requirement: Boolean operators
The system SHALL support AND (default), OR, and NOT boolean operators in search queries. Space-separated terms use AND. "OR" between terms uses OR. A leading "-" or "NOT " prefix excludes terms.

#### Scenario: AND search (default)
- **WHEN** searching for "meeting notes"
- **THEN** only notes containing BOTH "meeting" AND "notes" SHALL be returned

#### Scenario: OR search
- **WHEN** searching for "urgent OR important"
- **THEN** notes containing EITHER "urgent" OR "important" SHALL be returned

#### Scenario: NOT search
- **WHEN** searching for "meeting -lunch"
- **THEN** notes containing "meeting" but NOT "lunch" SHALL be returned

#### Scenario: Combined boolean query
- **WHEN** searching for "project OR task -completed"
- **THEN** notes containing "project" OR "task" but NOT "completed" SHALL be returned

### Requirement: TF-IDF relevance ranking
The system SHALL rank search results by TF-IDF score: term frequency (TF) within the note multiplied by inverse document frequency (IDF) across all notes.

#### Scenario: Ranked results
- **WHEN** search returns multiple notes matching "python"
- **THEN** the note with the highest TF-IDF score for "python" SHALL be first

#### Scenario: Sort by score
- **WHEN** search returns results
- **THEN** results SHALL be sorted in descending order by relevance score

### Requirement: Search all fields
The system SHALL search across both title and content fields combined into a single searchable text.

#### Scenario: Match in title
- **WHEN** a note has title "Grocery List" and content "Buy milk and eggs"
- **THEN** searching for "grocery" SHALL return this note

#### Scenario: Match in content
- **WHEN** a note has title "Random" and content "Important meeting at 3pm"
- **THEN** searching for "meeting" SHALL return this note
