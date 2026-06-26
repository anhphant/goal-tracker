PRAGMA foreign_keys = ON;

-- =========================
-- Categories
-- =========================
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- =========================
-- Goals
-- =========================
CREATE TABLE IF NOT EXISTS goals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    category_id INTEGER,

    name TEXT NOT NULL,
    description TEXT,

    target_hours REAL NOT NULL CHECK (target_hours > 0),
    daily_target REAL NOT NULL DEFAULT 1.0 CHECK (daily_target > 0),

    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (category_id)
        REFERENCES categories(id)
        ON DELETE SET NULL
);

-- =========================
-- Sessions
-- =========================
CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    goal_id INTEGER NOT NULL,

    duration REAL NOT NULL CHECK (duration > 0),
    note TEXT,

    started_at DATETIME NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (goal_id)
        REFERENCES goals(id)
        ON DELETE CASCADE
);

-- =========================
-- Deadlines
-- =========================
CREATE TABLE IF NOT EXISTS deadlines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    goal_id INTEGER NOT NULL,

    title TEXT NOT NULL,
    description TEXT,

    due_date DATETIME NOT NULL,

    completed INTEGER DEFAULT 0,
    completed_at DATETIME,

    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (goal_id)
        REFERENCES goals(id)
        ON DELETE CASCADE
);

-- =========================
-- Indexes
-- =========================
CREATE INDEX IF NOT EXISTS idx_goal_category
ON goals(category_id);

CREATE INDEX IF NOT EXISTS idx_session_goal
ON sessions(goal_id);

CREATE INDEX IF NOT EXISTS idx_session_started_at
ON sessions(started_at);

CREATE INDEX IF NOT EXISTS idx_deadline_goal
ON deadlines(goal_id);