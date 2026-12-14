import os
import aiosqlite
from config import settings

SCHEMA = '''
CREATE TABLE IF NOT EXISTS destinations (
  chat_id INTEGER PRIMARY KEY,
  title TEXT NOT NULL,
  chat_type TEXT NOT NULL,
  enabled INTEGER NOT NULL DEFAULT 1,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS publications (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  admin_id INTEGER NOT NULL,
  chat_id INTEGER NOT NULL,
  message_id INTEGER,
  kind TEXT NOT NULL,
  body TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS source_events (
  event_key TEXT PRIMARY KEY,
  region TEXT NOT NULL,
  status TEXT NOT NULL,
  source_time TEXT,
  received_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS source_state (
  source_key TEXT PRIMARY KEY,
  state TEXT NOT NULL,
  source_time TEXT,
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS schedule_snapshots (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  queue TEXT NOT NULL,
  schedule_date TEXT NOT NULL,
  intervals_json TEXT NOT NULL,
  fingerprint TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE(queue, schedule_date, fingerprint)
);
CREATE TABLE IF NOT EXISTS health_checks (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  component TEXT NOT NULL,
  status TEXT NOT NULL,
  details TEXT,
  checked_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
'''

async def init_db() -> None:
    os.makedirs(os.path.dirname(settings.database_path) or '.', exist_ok=True)
    async with aiosqlite.connect(settings.database_path) as db:
        await db.executescript(SCHEMA)
        await db.commit()

async def connect():
    db = await aiosqlite.connect(settings.database_path)
    db.row_factory = aiosqlite.Row
    return db
