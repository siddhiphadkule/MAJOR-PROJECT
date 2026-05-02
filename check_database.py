import sqlite3

# Connect to database
conn = sqlite3.connect('chatbot.db')
cursor = conn.cursor()

print("=" * 60)
print("DATABASE CONTENTS")
print("=" * 60)

# Check conversations table
cursor.execute("SELECT COUNT(*) FROM conversations")
conv_count = cursor.fetchone()[0]
print(f"\n📊 Conversations table: {conv_count} records")

if conv_count > 0:
    cursor.execute("SELECT * FROM conversations")
    print("\nConversations:")
    for row in cursor.fetchall():
        print(f"  ID: {row[0]}")
        print(f"  User: {row[1]}")
        print(f"  Bot: {row[2]}")
        print(f"  Time: {row[3]}")
        print(f"  Crisis: {row[4]}")
        print()

# Check crisis_logs table
cursor.execute("SELECT COUNT(*) FROM crisis_logs")
crisis_count = cursor.fetchone()[0]
print(f"📊 Crisis logs table: {crisis_count} records")

if crisis_count > 0:
    cursor.execute("SELECT * FROM crisis_logs")
    print("\nCrisis Logs:")
    for row in cursor.fetchall():
        print(f"  ID: {row[0]}")
        print(f"  Message: {row[1]}")
        print(f"  Keywords: {row[2]}")
        print(f"  Time: {row[3]}")
        print()

# List all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print(f"\n📋 Tables in database: {[table[0] for table in tables]}")

print("=" * 60)

conn.close()