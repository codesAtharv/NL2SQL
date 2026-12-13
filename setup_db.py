import sqlite3
from pathlib import Path

db = sqlite3.connect(Path(__file__).parent / "college.db")
db.execute("CREATE TABLE IF NOT EXISTS students "
           "(id INTEGER PRIMARY KEY, name TEXT, branch TEXT, marks INTEGER)")
db.executemany("INSERT OR IGNORE INTO students VALUES (?,?,?,?)", [
    (1, "Asha", "AI", 85), (2, "Ravi", "IT", 72), (3, "Meena", "CSE", 91),
    (4, "Karan", "AI", 64), (5, "Neha", "IT", 88),
])
db.commit()
db.close()
print("college.db is ready")
