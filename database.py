import sqlite3

conn = sqlite3.connect("reports.db")
cursor = conn.cursor()

cursor.execute("DROP TABLE IF EXISTS reports")

cursor.execute("""
CREATE TABLE reports(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_id TEXT,
    name TEXT,
    email TEXT,
    issue TEXT,
    description TEXT,
    latitude TEXT,
    longitude TEXT,
    address TEXT,
    status TEXT,
    priority TEXT,
    confidence REAL,
    image_path TEXT
)
""")

conn.commit()
conn.close()

print("Table created successfully.")