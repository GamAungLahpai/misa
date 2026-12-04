PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS curriculums (
    id INTEGER PRIMARY KEY,
    curriculum_code TEXT NOT NULL UNIQUE,
    programme_name TEXT NOT NULL,
    specialization TEXT,
    total_credits INTEGER NOT NULL,
    curriculum_year INTEGER
);

CREATE TABLE IF NOT EXISTS curriculum_sections (
    id INTEGER PRIMARY KEY,
    curriculum_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    required_credits INTEGER NOT NULL,
    FOREIGN KEY (curriculum_id)
        REFERENCES curriculums(id)
);

CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY,
    course_code TEXT UNIQUE,
    name TEXT NOT NULL,
    credits REAL NOT NULL CHECK (credits > 0)
);

CREATE TABLE IF NOT EXISTS curriculum_courses (
    id INTEGER PRIMARY KEY,
    section_id INTEGER NOT NULL,
    course_id INTEGER NOT NULL,
    UNIQUE (section_id, course_id),
    FOREIGN KEY (section_id)
        REFERENCES curriculum_sections(id),
    FOREIGN KEY (course_id)
        REFERENCES courses(id)
);

CREATE TABLE IF NOT EXISTS course_implementations (
    id INTEGER PRIMARY KEY,
    course_id INTEGER NOT NULL,
    implementation_code TEXT NOT NULL UNIQUE,
    academic_year TEXT,
    study_period TEXT,
    FOREIGN KEY (course_id)
        REFERENCES courses(id)
);

CREATE TABLE IF NOT EXISTS course_relationships (
    id INTEGER PRIMARY KEY,
    source_course_id INTEGER NOT NULL,
    target_course_id INTEGER NOT NULL,
    relationship_type TEXT NOT NULL,
    UNIQUE (
        source_course_id,
        target_course_id,
        relationship_type
    ),
    CHECK (source_course_id != target_course_id),
    FOREIGN KEY (source_course_id)
        REFERENCES courses(id),
    FOREIGN KEY (target_course_id)
        REFERENCES courses(id)
);

CREATE TABLE IF NOT EXISTS course_feedback (
    id INTEGER PRIMARY KEY,
    implementation_id INTEGER NOT NULL,
    overall_rating INTEGER NOT NULL
        CHECK (overall_rating BETWEEN 1 AND 5),
    difficulty_rating INTEGER NOT NULL
        CHECK (difficulty_rating BETWEEN 1 AND 5),
    workload_hours_per_week REAL NOT NULL
        CHECK (workload_hours_per_week >= 0),
    teaching_rating INTEGER NOT NULL
        CHECK (teaching_rating BETWEEN 1 AND 5),
    content_rating INTEGER NOT NULL
        CHECK (content_rating BETWEEN 1 AND 5),
    comment TEXT NOT NULL,
    is_synthetic INTEGER NOT NULL DEFAULT 1
        CHECK (is_synthetic IN (0, 1)),
    FOREIGN KEY (implementation_id)
        REFERENCES course_implementations(id)
);

CREATE TABLE IF NOT EXISTS chat_sessions (
    id TEXT PRIMARY KEY,
    course_id INTEGER,
    academic_year TEXT,
    study_year INTEGER,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (course_id)
        REFERENCES courses(id)
);

CREATE TABLE IF NOT EXISTS chat_messages (
    id INTEGER PRIMARY KEY,
    session_id TEXT NOT NULL,
    role TEXT NOT NULL
        CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id)
        REFERENCES chat_sessions(id)
        ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_implementation_course
    ON course_implementations(course_id);

CREATE INDEX IF NOT EXISTS idx_feedback_implementation
    ON course_feedback(implementation_id);

CREATE INDEX IF NOT EXISTS idx_chat_messages_session
    ON chat_messages(session_id);