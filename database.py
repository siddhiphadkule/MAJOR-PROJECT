import sqlite3
from datetime import datetime
import threading

class ChatbotDatabase:
    def __init__(self, db_name='chatbot.db'):
        self.db_name = db_name
        self.local = threading.local()
        self._init_db()
    
    def _get_connection(self):
        """Get thread-local database connection"""
        if not hasattr(self.local, 'conn') or self.local.conn is None:
            self.local.conn = sqlite3.connect(self.db_name, check_same_thread=False)
        return self.local.conn
    
    def _init_db(self):
        """Initialize database tables"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_message TEXT NOT NULL,
                bot_response TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                is_crisis BOOLEAN DEFAULT 0
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS crisis_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_message TEXT NOT NULL,
                keywords TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                alerts_sent INTEGER DEFAULT 0,
                resolved BOOLEAN DEFAULT 0
            )
        ''')
        
        conn.commit()
    
    def save_conversation(self, user_message, bot_response, is_crisis=False):
        """Save a conversation to database"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO conversations (user_message, bot_response, is_crisis)
            VALUES (?, ?, ?)
        ''', (user_message, bot_response, is_crisis))
        
        conn.commit()
        return cursor.lastrowid
    
    def save_crisis(self, user_message, keywords, alerts_sent=0):
        """Save a crisis event to database"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        keywords_str = ', '.join(keywords)
        
        cursor.execute('''
            INSERT INTO crisis_events (user_message, keywords, alerts_sent)
            VALUES (?, ?, ?)
        ''', (user_message, keywords_str, alerts_sent))
        
        conn.commit()
        return cursor.lastrowid
    
    def get_recent_conversations(self, limit=10):
        """Get recent conversations"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, user_message, bot_response, timestamp, is_crisis
            FROM conversations
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (limit,))
        
        return cursor.fetchall()
    
    def get_all_crises(self):
        """Get all crisis events"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, user_message, keywords, timestamp, alerts_sent, resolved
            FROM crisis_events
            ORDER BY timestamp DESC
        ''')
        
        return cursor.fetchall()
    
    def get_statistics(self):
        """Get chatbot statistics"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM conversations')
        total_conversations = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM crisis_events')
        total_crises = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM conversations WHERE is_crisis = 1')
        crisis_conversations = cursor.fetchone()[0]
        
        return {
            'total_conversations': total_conversations,
            'total_crises': total_crises,
            'crisis_conversations': crisis_conversations
        }
    
    def update_crisis_status(self, crisis_id, resolved=True):
        """Update crisis resolution status"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE crisis_events
            SET resolved = ?
            WHERE id = ?
        ''', (resolved, crisis_id))
        
        conn.commit()
    
    def close(self):
        """Close database connection"""
        if hasattr(self.local, 'conn') and self.local.conn:
            self.local.conn.close()
            self.local.conn = None