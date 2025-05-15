import os
import json
import logging
import uuid
from datetime import datetime
from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from chatbot import get_chatbot_response, setup_agents

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key")

# Initialize in-memory storage for development
# This replaces MongoDB for now
chats_memory = []
messages_memory = []

logging.info("Using in-memory storage for development")

# Setup AutoGen agents
assistant, user_proxy = setup_agents()

class JSONEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, datetime):
            return o.isoformat()
        return json.JSONEncoder.default(self, o)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat')
def chat():
    # Get chat history (from memory)
    try:
        # Sort chats by created_at in descending order
        chats = sorted(chats_memory, key=lambda x: x['created_at'], reverse=True)
    except Exception as e:
        logging.error(f"Error fetching chats: {e}")
        chats = []
    
    # Get or create a chat session
    chat_id = request.args.get('chat_id')
    
    if not chat_id and chats:
        # Redirect to the most recent chat if none specified
        return redirect(url_for('chat', chat_id=chats[0]['_id']))
    elif not chat_id:
        # Create a new chat if none exists
        try:
            # Create a new chat in memory
            new_chat = {
                '_id': str(uuid.uuid4()),
                'title': 'New Chat',
                'created_at': datetime.now()
            }
            chats_memory.append(new_chat)
            return redirect(url_for('chat', chat_id=new_chat['_id']))
        except Exception as e:
            logging.error(f"Error creating new chat: {e}")
            return render_template('chat.html', chats=[], error="Could not create new chat")
    
    return render_template('chat.html', chats=chats, chat_id=chat_id)

@app.route('/api/chats/new', methods=['POST'])
def create_new_chat():
    try:
        new_chat = {
            '_id': str(uuid.uuid4()),
            'title': 'New Chat',
            'created_at': datetime.now()
        }
        chats_memory.append(new_chat)
        
        return jsonify({
            'success': True,
            'chat': new_chat
        })
    except Exception as e:
        logging.error(f"Error creating chat: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/chats/<chat_id>/rename', methods=['POST'])
def rename_chat(chat_id):
    try:
        data = request.json
        new_title = data.get('title', 'Unnamed Chat')
        
        # Find and update the chat in memory
        for chat in chats_memory:
            if chat['_id'] == chat_id:
                chat['title'] = new_title
                break
        
        return jsonify({'success': True})
    except Exception as e:
        logging.error(f"Error renaming chat: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/chats/<chat_id>/messages', methods=['GET'])
def get_messages(chat_id):
    try:
        # Filter messages by chat_id and sort by timestamp
        chat_messages = [msg for msg in messages_memory if msg['chat_id'] == chat_id]
        chat_messages.sort(key=lambda x: x['timestamp'])
        
        return jsonify({
            'success': True,
            'messages': json.loads(JSONEncoder().encode(chat_messages))
        })
    except Exception as e:
        logging.error(f"Error fetching messages: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/chats/<chat_id>/messages', methods=['POST'])
def send_message(chat_id):
    try:
        data = request.json
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'error': 'Message cannot be empty'}), 400
        
        # Save user message
        user_msg = {
            '_id': str(uuid.uuid4()),
            'chat_id': chat_id,
            'sender': 'user',
            'content': user_message,
            'timestamp': datetime.now()
        }
        messages_memory.append(user_msg)
        
        # Update chat title if it's the first message
        chat_messages = [msg for msg in messages_memory if msg['chat_id'] == chat_id]
        if len(chat_messages) <= 1:
            # Use first few words of the first message as the chat title
            title_words = user_message.split()[:4]
            title = ' '.join(title_words) + ('...' if len(title_words) < len(user_message.split()) else '')
            
            # Update chat title in memory
            for chat in chats_memory:
                if chat['_id'] == chat_id:
                    chat['title'] = title
                    break
        
        # Get response from the chatbot
        bot_response = get_chatbot_response(user_message, assistant, user_proxy)
        
        # Filter response - simple filter for demonstration
        filtered_response = filter_response(bot_response)
        
        # Save bot response
        bot_msg = {
            '_id': str(uuid.uuid4()),
            'chat_id': chat_id,
            'sender': 'bot',
            'content': filtered_response,
            'timestamp': datetime.now()
        }
        messages_memory.append(bot_msg)
        
        # Format messages to return
        user_msg_copy = user_msg.copy()
        user_msg_copy['timestamp'] = user_msg_copy['timestamp'].isoformat()
        bot_msg_copy = bot_msg.copy()
        bot_msg_copy['timestamp'] = bot_msg_copy['timestamp'].isoformat()
        
        return jsonify({
            'success': True,
            'messages': [user_msg_copy, bot_msg_copy]
        })
    except Exception as e:
        logging.error(f"Error processing message: {e}")
        return jsonify({'error': str(e)}), 500

def filter_response(response):
    """
    Filter the chatbot response to remove any inappropriate content or format issues.
    This is a basic implementation and can be expanded based on specific requirements.
    """
    # Remove any trailing whitespace
    response = response.strip()
    
    # Ensure response is not empty
    if not response:
        return "I apologize, but I couldn't generate a proper response. Please try again."
    
    # Remove any "Agent (to User):" prefixes that might be in the response
    if response.startswith("Agent (to User):"):
        response = response[len("Agent (to User):"):].strip()
    
    # Remove any divider lines (lines with only dashes)
    lines = response.split("\n")
    filtered_lines = []
    for line in lines:
        if not line.strip() or not all(c == '-' for c in line.strip()):
            filtered_lines.append(line)
    
    response = "\n".join(filtered_lines).strip()
    
    # Format code blocks properly
    # If there's a code block without the proper markdown, wrap it
    if "```" not in response and ("import " in response or "def " in response or "class " in response):
        # Simple heuristic - if there's indented code that looks like Python
        lines = response.split("\n")
        in_code_block = False
        for i, line in enumerate(lines):
            if line.startswith("    ") and any(kw in line for kw in ["def ", "class ", "import ", "return ", "if ", "for "]):
                in_code_block = True
                if i > 0 and not lines[i-1].startswith("```"):
                    lines.insert(i, "```python")
            elif in_code_block and not line.startswith("    ") and line.strip():
                in_code_block = False
                lines.insert(i, "```")
        if in_code_block:
            lines.append("```")
        response = "\n".join(lines)
    
    return response

@app.route('/api/chats', methods=['GET'])
def get_chats():
    try:
        # Sort chats by created_at in descending order
        sorted_chats = sorted(chats_memory, key=lambda x: x['created_at'], reverse=True)
        
        return jsonify({
            'success': True,
            'chats': json.loads(JSONEncoder().encode(sorted_chats))
        })
    except Exception as e:
        logging.error(f"Error fetching chats list: {e}")
        return jsonify({'error': str(e)}), 500
