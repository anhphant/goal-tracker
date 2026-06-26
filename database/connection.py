import sqlite3
import threading

_local = threading.local()


def get_connection() -> sqlite3.Connection:
    """Return a per-thread persistent SQLite connection with performance PRAGMAs."""
    conn = getattr(_local, "conn", None)
    if conn is None:
        conn = sqlite3.connect("goals.db", check_same_thread=False)
        conn.row_factory = sqlite3.Row
        # Performance PRAGMAs — run once per connection
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA journal_mode = WAL")      # non-blocking reads during writes
        conn.execute("PRAGMA synchronous = NORMAL")    # safe + faster than FULL
        conn.execute("PRAGMA cache_size = -8000")      # 8 MB page cache
        conn.execute("PRAGMA temp_store = MEMORY")     # temp tables in RAM
        conn.execute("PRAGMA mmap_size = 67108864")    # 64 MB memory-mapped I/O
        _local.conn = conn
    return conn