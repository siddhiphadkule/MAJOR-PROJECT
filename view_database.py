import sqlite3
import json

def view_database():
    """View all data in the chatbot database"""
    
    # Connect to database
    conn = sqlite3.connect('chatbot.db')
    cursor = conn.cursor()
    
    print("\n" + "="*80)
    print("🗄️  CHATBOT DATABASE VIEWER")
    print("="*80)
    
    # ===== STATISTICS =====
    print("\n📊 DATABASE STATISTICS")
    print("-"*80)
    
    cursor.execute("SELECT COUNT(*) FROM conversations")
    total_convs = cursor.fetchone()[0]
    print(f"  Total conversations: {total_convs}")
    
    cursor.execute("SELECT COUNT(*) FROM conversations WHERE crisis_detected = 1")
    crisis_convs = cursor.fetchone()[0]
    print(f"  Crisis conversations: {crisis_convs}")
    
    cursor.execute("SELECT COUNT(*) FROM crisis_logs")
    total_crises = cursor.fetchone()[0]
    print(f"  Total crisis events: {total_crises}")
    
    if total_convs > 0:
        crisis_rate = (crisis_convs / total_convs) * 100
        print(f"  Crisis rate: {crisis_rate:.1f}%")
    
    # ===== ALL CONVERSATIONS =====
    print("\n" + "="*80)
    print("💬 ALL CONVERSATIONS")
    print("="*80)
    
    cursor.execute("""
        SELECT id, user_input, bot_response, timestamp, crisis_detected 
        FROM conversations 
        ORDER BY timestamp DESC
    """)
    
    conversations = cursor.fetchall()
    
    if conversations:
        for conv in conversations:
            conv_id, user_msg, bot_msg, timestamp, is_crisis = conv
            crisis_badge = "🚨 CRISIS" if is_crisis else "✅ Normal"
            
            print(f"\n[ID: {conv_id}] {timestamp} - {crisis_badge}")
            print(f"  👤 User: {user_msg}")
            print(f"  🤖 Bot:  {bot_msg[:150]}{'...' if len(bot_msg) > 150 else ''}")
    else:
        print("  No conversations found in database.")
    
    # ===== CRISIS LOGS =====
    print("\n" + "="*80)
    print("🚨 CRISIS EVENT LOGS")
    print("="*80)
    
    cursor.execute("""
        SELECT id, user_message, keywords_detected, timestamp, alerts_sent, resolved 
        FROM crisis_logs 
        ORDER BY timestamp DESC
    """)
    
    crises = cursor.fetchall()
    
    if crises:
        for crisis in crises:
            crisis_id, msg, keywords, timestamp, alerts, resolved = crisis
            status = "✅ Resolved" if resolved else "⚠️  Active"
            
            print(f"\n[Crisis ID: {crisis_id}] {timestamp} - {status}")
            print(f"  Message: {msg}")
            print(f"  Keywords: {keywords}")
            print(f"  Alerts sent: {alerts}")
    else:
        print("  ✅ No crisis events found.")
    
    # ===== RECENT ACTIVITY =====
    print("\n" + "="*80)
    print("⏰ RECENT ACTIVITY (Last 5)")
    print("="*80)
    
    cursor.execute("""
        SELECT user_input, timestamp 
        FROM conversations 
        ORDER BY timestamp DESC 
        LIMIT 5
    """)
    
    recent = cursor.fetchall()
    
    if recent:
        for msg, timestamp in recent:
            print(f"  [{timestamp}] {msg}")
    else:
        print("  No recent activity.")
    
    # ===== DATABASE INFO =====
    print("\n" + "="*80)
    print("ℹ️  DATABASE INFORMATION")
    print("="*80)
    
    # Get database size
    import os
    if os.path.exists('chatbot.db'):
        size = os.path.getsize('chatbot.db')
        size_kb = size / 1024
        print(f"  Database file: chatbot.db")
        print(f"  File size: {size_kb:.2f} KB")
    
    # Get table names
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    print(f"  Tables: {[table[0] for table in tables]}")
    
    # Get first and last conversation timestamps
    cursor.execute("SELECT MIN(timestamp), MAX(timestamp) FROM conversations")
    first, last = cursor.fetchone()
    if first:
        print(f"  First conversation: {first}")
        print(f"  Last conversation: {last}")
    
    print("\n" + "="*80 + "\n")
    
    conn.close()

if __name__ == "__main__":
    try:
        view_database()
    except sqlite3.OperationalError as e:
        print(f"\n❌ Error: {e}")
        print("Make sure 'chatbot.db' exists in the current directory.")
        print("Run your chatbot first to create the database.\n")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}\n")