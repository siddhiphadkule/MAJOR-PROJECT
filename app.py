import os
import json
import ssl
import random
import nltk
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from database import ChatbotDatabase

# Fix SSL for nltk downloads
ssl._create_default_https_context = ssl._create_unverified_context
nltk.download('punkt')

# Load intents JSON file
with open('intents.json', 'r') as f:
    intents = json.load(f)  # JSON is a list

# Prepare training data
corpus = []
labels = []

for intent in intents:  # iterate directly over list
    for pattern in intent['patterns']:
        corpus.append(pattern)
        labels.append(intent['tag'])

# Vectorize patterns
vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(corpus)
y = labels

# Train model
model = LogisticRegression()
model.fit(X, y)
db = ChatbotDatabase()
print("✓ Database connected and ready!\n")

# Crisis keywords list
CRISIS_KEYWORDS = [
    'suicide', 'kill myself', 'end my life', 'want to die',
    'harm myself', 'self harm', 'not worth living', 'better off dead',
    'no reason to live', 'end it all', 'cutting myself', 'overdose'
]

def detect_crisis_keywords(text):
    """Detect if text contains crisis keywords"""
    text_lower = text.lower()
    detected = []
    
    for keyword in CRISIS_KEYWORDS:
        if keyword in text_lower:
            detected.append(keyword)
    
    return detected


def get_response(user_input):
    """Get response and save to database"""
    
    # Step 1: Check for crisis keywords
    crisis_keywords = detect_crisis_keywords(user_input)
    
    if crisis_keywords:
        # CRISIS DETECTED!
        response = (
            "I'm very concerned about what you're sharing. "
            "Please call 988 (National Suicide Prevention Lifeline) immediately. "
            "Your life matters and help is available 24/7. "
            "You can also text HOME to 741741 for Crisis Text Line."
        )
        
        # Save crisis to database
        crisis_id = db.save_crisis(user_input, crisis_keywords, alerts_sent=0)
        
        # Save to conversations
        db.save_conversation(user_input, response, is_crisis=True)
        
        # Alert in console
        print(f"\n🚨 CRISIS DETECTED (ID: {crisis_id})")
        print(f"Keywords found: {crisis_keywords}\n")
        
        return response
    
    # Step 2: Normal conversation - use ML model
    user_vec = vectorizer.transform([user_input])
    predicted_tag = model.predict(user_vec)[0]

    response = None
    for intent in intents:
        if intent['tag'] == predicted_tag:
            response = random.choice(intent['responses'])
            break
    
    if not response:
        response = "Sorry, I didn't understand that."
    
    # Step 3: Save normal conversation to database
    db.save_conversation(user_input, response, is_crisis=False)
    
    return response

# Console-based chat loop
if __name__ == "__main__":
    print("="*70)
    print(" 🤖 MENTAL HEALTH CHATBOT WITH DATABASE")
    print("="*70)
    print("\n📋 Available Commands:")
    print("  • Type normally to chat")
    print("  • 'history' - View recent conversations")
    print("  • 'crisis' - View crisis event logs")
    print("  • 'stats' - View statistics")
    print("  • 'quit' - Exit chatbot")
    print("\n⚠️  IMPORTANT: If you're in crisis, please call 988 immediately!")
    print("="*70 + "\n")
    
    while True:
        user_input = input("You: ").strip()
        
        # Exit command
        if user_input.lower() == "quit":
            db.close()
            print("\n👋 Goodbye! Take care of yourself.")
            break
        
        # View conversation history
        if user_input.lower() == "history":
            conversations = db.get_recent_conversations(limit=10)
            print("\n" + "="*70)
            print("📝 RECENT CONVERSATIONS (Last 10)")
            print("="*70)
            
            if conversations:
                for conv in conversations:
                    conv_id, user_msg, bot_msg, timestamp, is_crisis = conv
                    crisis_flag = " 🚨 CRISIS" if is_crisis else ""
                    print(f"\n[{timestamp}]{crisis_flag}")
                    print(f"  You: {user_msg}")
                    print(f"  Bot: {bot_msg[:100]}...")  # Truncate long responses
            else:
                print("No conversations yet.")
            
            print("="*70 + "\n")
            continue
        
        # View crisis logs
        if user_input.lower() == "crisis":
            crises = db.get_all_crises()
            print("\n" + "="*70)
            print("🚨 CRISIS EVENT LOGS")
            print("="*70)
            
            if crises:
                for crisis in crises:
                    crisis_id, msg, keywords, timestamp, alerts, resolved = crisis
                    status = "✅ Resolved" if resolved else "⚠️  Active"
                    print(f"\n[ID: {crisis_id}] {timestamp} - {status}")
                    print(f"  Message: {msg}")
                    print(f"  Keywords: {keywords}")
                    print(f"  Alerts sent: {alerts}")
            else:
                print("✅ No crisis events recorded.")
            
            print("="*70 + "\n")
            continue
        
        # View statistics
        if user_input.lower() == "stats":
            stats = db.get_statistics()
            print("\n" + "="*70)
            print("📊 CHATBOT STATISTICS")
            print("="*70)
            print(f"  Total conversations: {stats['total_conversations']}")
            print(f"  Crisis events detected: {stats['total_crises']}")
            print(f"  Crisis conversations: {stats['crisis_conversations']}")
            
            if stats['total_conversations'] > 0:
                crisis_rate = (stats['crisis_conversations'] / stats['total_conversations']) * 100
                print(f"  Crisis rate: {crisis_rate:.1f}%")
            
            print("="*70 + "\n")
            continue
        
        # Normal conversation
        if user_input:  # Only process if not empty
            response = get_response(user_input)
            print(f"Bot: {response}\n")