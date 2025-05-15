import autogen
import logging
import random

# Replace with your LM Studio base URL and API key if needed
LOCAL_API_BASE = "http://127.0.0.1:1234/v1"
API_KEY = "lm-studio"  # Use anything if LM Studio doesn't need it

# Demo mode - When False, will try to connect to LM Studio
DEMO_MODE = False

# For demo mode: Sample responses to common questions
DEMO_RESPONSES = [
    "AutoGen is a framework for building multi-agent conversational systems. It allows multiple agents to collaborate and solve tasks together.",
    "I'm a virtual assistant powered by AutoGen. In a real deployment, I would use LM Studio to generate responses, but I'm currently in demo mode.",
    "To work with AutoGen, you first need to define your agents with specific roles and capabilities. Then you can orchestrate their interactions to handle complex tasks.",
    "The advantage of multi-agent systems is that they can break down complex problems into smaller parts that specialized agents can handle.",
    "Python is a high-level, interpreted programming language that's great for beginners and professionals alike. It has a clean syntax and extensive libraries.",
    "Machine learning is a subset of artificial intelligence that focuses on building systems that learn from data rather than being explicitly programmed.",
    "Natural Language Processing (NLP) is a field of AI that focuses on the interaction between computers and human language.",
    "The weather forecast is not something I can provide in real-time. I don't have access to current weather data.",
    "AutoGen was developed by Microsoft Research to simplify the development of LLM applications.",
    "To get more information about AutoGen, you can visit the official documentation at https://microsoft.github.io/autogen/."
]

def setup_agents():
    """Set up and return the autogen agents."""
    try:
        # Common configuration
        llm_config = {
            "model": "deepseek-r1-distill-qwen-7b",  # Replace with your model name (or anything if not strict)
            "api_key": API_KEY,
            "base_url": LOCAL_API_BASE,
            "temperature": 0.6,  # Lower temperature for more focused responses
        }

        # Define the assistant agent (e.g., helpful AI)
        assistant = autogen.AssistantAgent(
            name="Agent",
            llm_config=llm_config if not DEMO_MODE else None,  # Use None in demo mode
            system_message="You are a helpful assistant with expertise in AutoGen, programming, and general knowledge. Answer questions clearly and concisely, keeping your responses focused on the user's query. Avoid adding unrelated information. For simple greetings, just say hello and ask how you can help.",
        )

        # Define the human user proxy (takes manual input)
        user_proxy = autogen.UserProxyAgent(
            name="User",
            code_execution_config=False,  # Disable code execution unless needed
            human_input_mode="NEVER",    # Never wait for user input since we'll feed it programmatically
        )
        
        logging.info("Successfully initialized AutoGen agents in %s mode", "DEMO" if DEMO_MODE else "LM Studio")
        return assistant, user_proxy
    
    except Exception as e:
        logging.error(f"Error setting up AutoGen agents: {e}")
        # Return dummy agents if there's an error
        return None, None

def get_chatbot_response(user_message, assistant, user_proxy):
    """Get a response from the chatbot for the given user message."""
    try:
        if not assistant or not user_proxy:
            return "Sorry, there was an issue connecting to the chatbot. Please try again later."
        
        if DEMO_MODE:
            # In demo mode, return a random response or a more specific one based on the message
            user_message_lower = user_message.lower()
            
            if "autogen" in user_message_lower:
                return "AutoGen is a framework from Microsoft Research that enables the development of LLM applications using multiple agents that can converse with each other to solve tasks."
            elif "hello" in user_message_lower or "hi" in user_message_lower or "hey" in user_message_lower:
                return "Hello! I'm your AutoGen-powered assistant. How can I help you today?"
            elif "help" in user_message_lower or "can you" in user_message_lower:
                return "I'm here to help! I can answer questions about AutoGen, programming, AI concepts, and more. What would you like to know?"
            else:
                # Return a random response from our sample list
                return random.choice(DEMO_RESPONSES)
        
        # If not in demo mode, use direct OpenAI API call instead of AutoGen
        try:
            import openai
            
            # Configure OpenAI client to use LM Studio
            client = openai.OpenAI(
                api_key=API_KEY,
                base_url=LOCAL_API_BASE
            )
            
            # For greetings and simple messages, use predefined responses
            user_message_lower = user_message.lower().strip()
            
            # Common greetings
            greetings = ["hi", "hello", "hey", "greetings", "hola", "hi there", "hello there", "yo", 
                         "howdy", "good morning", "good afternoon", "good evening", "morning", "afternoon", 
                         "evening", "sup", "what's up", "heya"]
            
            # Check for exact matches or if message starts with a greeting
            if user_message_lower in greetings or any(user_message_lower.startswith(g) for g in greetings):
                return "Hello! I'm your AutoGen-powered assistant. How can I help you today?"
            
            # How are you variations
            how_are_you = ["how are you", "how are you doing", "how are you today", "how do you do", 
                          "how's it going", "how are things", "how have you been", "how's your day",
                          "are you well", "doing well", "how's everything"]
            
            if user_message_lower in how_are_you or any(user_message_lower.startswith(g) for g in how_are_you):
                return "I'm doing well, thank you for asking! I'm ready to assist you. What can I help you with today?"
                
            # Thank you variations
            thanks = ["thanks", "thank you", "thx", "ty", "appreciate it", "thanks a lot", "thank you very much",
                     "thank you so much", "thanks for your help", "thank you for your assistance"]
            
            if user_message_lower in thanks or any(user_message_lower.startswith(g) for g in thanks):
                return "You're welcome! If you have any more questions, feel free to ask."
                
            # For other messages, make a direct API call
            response = client.chat.completions.create(
                model="deepseek-r1-distill-qwen-7b",  # This is just a placeholder name
                messages=[
                    {"role": "system", "content": "You are a helpful assistant with expertise in AutoGen, programming, and general knowledge. Answer questions clearly and concisely, keeping your responses focused on the user's query. Avoid adding unrelated information. For simple greetings, just say hello and ask how you can help."},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.6,  # Lower temperature for more focused responses
            )
            
            # Extract and clean the response content
            if response and response.choices and len(response.choices) > 0:
                content = response.choices[0].message.content
                # Clean up the response by removing the thinking section if present
                clean_content = clean_response(content)
                return clean_content
            else:
                return "I couldn't generate a response at this time. Please try again."
                
        except Exception as lm_error:
            logging.error(f"Error connecting to LM Studio: {lm_error}")
            return "Unable to connect to LM Studio. Please make sure LM Studio is running at http://127.0.0.1:1234/v1 with a model loaded."
    
    except Exception as e:
        logging.error(f"Error getting chatbot response: {e}")
        return f"Sorry, there was an error processing your request: {str(e)}"

def clean_response(response):
    """Clean up the response to remove any thinking section or other artifacts."""
    # Check if the response contains the thinking section marker
    if "<think>" in response and "</think>" in response:
        # Extract everything between the closing </think> tag and the end of the text
        try:
            think_end = response.find("</think>") + len("</think>")
            cleaned = response[think_end:].strip()
            return cleaned
        except:
            pass
    
    # Remove any lines that start with "Agent (to User):" or similar patterns
    lines = response.split("\n")
    cleaned_lines = []
    skip_next = False
    
    for line in lines:
        # Skip lines that look like message headers
        if "Agent (to User):" in line or "User (to Agent):" in line:
            continue
        # Skip divider lines with multiple dashes
        if line.strip() and all(c == '-' for c in line.strip()):
            continue
        # Add the line to our cleaned response
        cleaned_lines.append(line)
    
    # Join the remaining lines
    cleaned = "\n".join(cleaned_lines).strip()
    
    return cleaned
