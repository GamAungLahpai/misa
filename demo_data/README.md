# Fictional demo data

Northbridge Institute of Technology and the DEMOAI26 curriculum are invented examples. All course content and feedback are synthetic and unrelated to Metropolia or any real student.

- `cleaned.md`: six course records (35 ECTS) with implementation codes, sections, assessment and prerequisites.
- `synthetic_feedback.json`: 180 simulated feedback records, 30 per course implementation.

The feedback JSON uses the documented MISA feedback fields. The Markdown follows the previously documented course headings and metadata convention; exact importer labels, curriculum defaults and relationship import behavior must be checked against the current ingestion source. The prerequisite descriptions are examples, not proof that relational rows are imported automatically.

Do not replace an existing private dataset or import into an existing populated database. Use an isolated demo database and Chroma directory. This package has not been run through MISA's ingestion scripts. The files are safe to distribute as fictional examples; keep generated databases, conversations and private source data out of Git.
