import autogen

# Replace with your LM Studio base URL and API key if needed
LOCAL_API_BASE = "http://127.0.0.1:1234/v1"
API_KEY = "lm-studio"  # Use anything if LM Studio doesn't need it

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
    llm_config=llm_config,
    system_message="You are a helpful assistant. Answer the user's questions clearly and concisely.",
)

# Define the human user proxy (takes manual input)
user = autogen.UserProxyAgent(
    name="User",
    code_execution_config=False,  # Disable code execution unless needed
    human_input_mode="ALWAYS",    # Always wait for user input
)

# Start the conversation
user.initiate_chat(assistant, message="Hello!")