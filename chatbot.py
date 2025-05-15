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
            "temperature": 0.7,
        }

        # Define the assistant agent (e.g., helpful AI)
        assistant = autogen.AssistantAgent(
            name="Agent",
            llm_config=llm_config if not DEMO_MODE else None,  # Use None in demo mode
            system_message="You are a helpful assistant. Answer the user's questions clearly and concisely.",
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
        
        # If not in demo mode, use AutoGen to get a response
        try:
            # Set up a custom response handler to capture the assistant's response
            response_content = []
            
            def custom_response_handler(message):
                response_content.append(message.get("content", ""))
                return False  # Don't let default response handler execute
                
            # Register the custom handler
            user_proxy.register_reply(
                [assistant],
                custom_response_handler,
                position=0,  # Add to beginning of reply methods list
            )
            
            # Initiate chat with the user message
            user_proxy.initiate_chat(
                assistant,
                message=user_message,
                clear_history=False  # Don't clear history
            )
            
            # Get the response
            if response_content:
                return response_content[0]
            else:
                return "I couldn't generate a response at this time. Please try again."
                
        except Exception as lm_error:
            logging.error(f"Error connecting to LM Studio: {lm_error}")
            return "Unable to connect to LM Studio. Please make sure LM Studio is running at http://127.0.0.1:1234/v1 with a model loaded."
    
    except Exception as e:
        logging.error(f"Error getting chatbot response: {e}")
        return f"Sorry, there was an error processing your request: {str(e)}"
