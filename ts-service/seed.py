import sqlite3
import datetime

conn = sqlite3.connect('dev.sqlite')
cursor = conn.cursor()

now = datetime.datetime.now().isoformat()

try:
    cursor.execute("INSERT INTO sample_workspaces (id, name, created_at) VALUES ('1', 'Test Workspace', ?)", (now,))
except Exception as e:
    print("Workspace exists or error:", e)

try:
    cursor.execute("INSERT INTO sample_candidates (id, full_name, email, workspace_id, created_at) VALUES ('1', 'John Doe', 'john@example.com', '1', ?)", (now,))
except Exception as e:
    print("Candidate exists or error:", e)

conn.commit()
conn.close()
print("Seeding complete.")
