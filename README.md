# ChatBot Using AutoGen

This project is a multi-agent conversational chatbot built with Python and Flask, leveraging Microsoft's AutoGen framework. It features a web-based chat interface and supports collaborative problem-solving using multiple AI agents.

## Features
- Multi-agent conversation powered by AutoGen
- Web interface using Flask
- Modular code structure
- Easy to extend and customize

## Project Structure
- `app.py` - Main Flask application
- `chatbot.py` - Chatbot logic and agent setup
- `static/` - Static files (CSS, JS)
- `templates/` - HTML templates
- `pyproject.toml` - Project dependencies and metadata

## Getting Started
1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   Or install packages listed in `pyproject.toml`.

2. **Run the app:**
   ```bash
   python app.py
   ```
   The app will be available at `http://127.0.0.1:5000/` by default.

## Requirements
- Python 3.8+
- Flask
- AutoGen (Microsoft)

## Customization
- Update agent logic in `chatbot.py` as needed.
- Modify UI in `templates/` and `static/` folders.

## License
This project is for educational/demo purposes.
