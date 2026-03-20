import sqlite3
from datetime import datetime, date
import random


class Database:
    def __init__(self, path="family_bot.db"):
        self.path = path
        self._init()

    def _conn(self):
        return sqlite3.connect(self.path)

    def _init(self):
        with self._conn() as c:
            c.executescript("""
                CREATE TABLE IF NOT EXISTS birthdays (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    birth_date TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    event_date TEXT NOT NULL,
                    description TEXT,
                    author TEXT,
                    created_at TEXT DEFAULT (datetime('now'))
                );
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    description TEXT NOT NULL,
                    amount REAL NOT NULL,
                    author TEXT,
                    created_at TEXT DEFAULT (datetime('now'))
                );
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    description TEXT NOT NULL,
                    assignee TEXT,
                    done INTEGER DEFAULT 0,
                    author TEXT,
                    created_at TEXT DEFAULT (datetime('now'))
                );
                CREATE TABLE IF NOT EXISTS polls (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    question TEXT NOT NULL,
                    options TEXT NOT NULL,
                    author TEXT,
                    active INTEGER DEFAULT 1,
                    created_at TEXT DEFAULT (datetime('now'))
                );
                CREATE TABLE IF NOT EXISTS votes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    poll_id INTEGER,
                    option_idx INTEGER,
                    voter TEXT,
                    FOREIGN KEY(poll_id) REFERENCES polls(id)
                );
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    text TEXT,
                    photo_id TEXT,
                    author TEXT,
                    created_at TEXT DEFAULT (datetime('now'))
                );
            """)

    # ── Birthdays ──────────────────────────────────────────────────────────────
    def add_birthday(self, name: str, birth_date: str):
        with self._conn() as c:
            c.execute("INSERT INTO birthdays (name, birth_date) VALUES (?, ?)", (name, birth_date))

    def get_birthdays(self):
        with self._conn() as c:
            return c.execute("SELECT name, birth_date FROM birthdays ORDER BY substr(birth_date,6)").fetchall()

    def get_upcoming_birthdays(self, days: int):
        today = date.today()
        results = []
        with self._conn() as c:
            rows = c.execute("SELECT name, birth_date FROM birthdays").fetchall()
        for name, birth_date in rows:
            bd = datetime.strptime(birth_date, "%Y-%m-%d").date()
            this_year = bd.replace(year=today.year)
            if this_year < today:
                this_year = this_year.replace(year=today.year + 1)
            delta = (this_year - today).days
            if 0 <= delta <= days:
                results.append((name, birth_date, delta))
        results.sort(key=lambda x: x[2])
        return results

    # ── Events ─────────────────────────────────────────────────────────────────
    def add_event(self, title, event_date, description, author):
        with self._conn() as c:
            c.execute("INSERT INTO events (title, event_date, description, author) VALUES (?,?,?,?)",
                      (title, event_date, description, author))

    def get_events(self):
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        with self._conn() as c:
            return c.execute(
                "SELECT title, event_date, description, author FROM events WHERE event_date >= ? ORDER BY event_date",
                (now,)
            ).fetchall()

    # ── Expenses ───────────────────────────────────────────────────────────────
    def add_expense(self, description, amount, author):
        with self._conn() as c:
            c.execute("INSERT INTO expenses (description, amount, author) VALUES (?,?,?)",
                      (description, amount, author))

    def get_recent_expenses(self, limit=10):
        with self._conn() as c:
            return c.execute(
                "SELECT description, amount, author, created_at FROM expenses ORDER BY created_at DESC LIMIT ?",
                (limit,)
            ).fetchall()

    def get_total_expenses(self):
        month = datetime.now().strftime("%Y-%m")
        with self._conn() as c:
            row = c.execute(
                "SELECT COALESCE(SUM(amount),0) FROM expenses WHERE created_at LIKE ?",
                (f"{month}%",)
            ).fetchone()
        return row[0]

    def get_expense_stats(self):
        month = datetime.now().strftime("%Y-%m")
        with self._conn() as c:
            return c.execute(
                "SELECT author, SUM(amount) FROM expenses WHERE created_at LIKE ? GROUP BY author ORDER BY SUM(amount) DESC",
                (f"{month}%",)
            ).fetchall()

    # ── Tasks ──────────────────────────────────────────────────────────────────
    def add_task(self, description, assignee, author):
        with self._conn() as c:
            c.execute("INSERT INTO tasks (description, assignee, author) VALUES (?,?,?)",
                      (description, assignee, author))

    def get_tasks(self):
        with self._conn() as c:
            return c.execute(
                "SELECT id, description, assignee, done, author FROM tasks WHERE done=0 ORDER BY created_at DESC"
            ).fetchall()

    def get_tasks_for(self, name):
        with self._conn() as c:
            return c.execute(
                "SELECT id, description, done FROM tasks WHERE done=0 AND (assignee=? OR assignee='Всі')",
                (name,)
            ).fetchall()

    def complete_task(self, task_id):
        with self._conn() as c:
            c.execute("UPDATE tasks SET done=1 WHERE id=?", (task_id,))

    # ── Polls ──────────────────────────────────────────────────────────────────
    def add_poll(self, question, options, author):
        import json
        with self._conn() as c:
            cur = c.execute(
                "INSERT INTO polls (question, options, author) VALUES (?,?,?)",
                (question, json.dumps(options, ensure_ascii=False), author)
            )
            return cur.lastrowid

    def vote(self, poll_id, option_idx, voter):
        with self._conn() as c:
            existing = c.execute(
                "SELECT id FROM votes WHERE poll_id=? AND voter=?", (poll_id, voter)
            ).fetchone()
            if existing:
                c.execute("UPDATE votes SET option_idx=? WHERE poll_id=? AND voter=?",
                          (option_idx, poll_id, voter))
            else:
                c.execute("INSERT INTO votes (poll_id, option_idx, voter) VALUES (?,?,?)",
                          (poll_id, option_idx, voter))

    def get_poll_results(self, poll_id):
        import json
        with self._conn() as c:
            row = c.execute("SELECT question, options FROM polls WHERE id=?", (poll_id,)).fetchone()
            if not row:
                return None, []
            question, options_json = row
            options = json.loads(options_json)
            counts = {}
            for i, opt in enumerate(options):
                counts[opt] = 0
            votes = c.execute("SELECT option_idx FROM votes WHERE poll_id=?", (poll_id,)).fetchall()
            for (idx,) in votes:
                if 0 <= idx < len(options):
                    counts[options[idx]] += 1
            return question, [(opt, cnt) for opt, cnt in counts.items()]

    def get_active_polls(self):
        with self._conn() as c:
            return c.execute("SELECT id, question FROM polls WHERE active=1 ORDER BY created_at DESC").fetchall()

    # ── Memories ───────────────────────────────────────────────────────────────
    def add_memory(self, text, photo_id, author):
        with self._conn() as c:
            c.execute("INSERT INTO memories (text, photo_id, author) VALUES (?,?,?)",
                      (text, photo_id, author))

    def get_random_memory(self):
        with self._conn() as c:
            rows = c.execute("SELECT id, text, photo_id, author, created_at FROM memories").fetchall()
        if not rows:
            return None
        return random.choice(rows)

    def get_all_memories(self):
        with self._conn() as c:
            return c.execute(
                "SELECT id, text, photo_id, author, created_at FROM memories ORDER BY created_at DESC"
            ).fetchall()
