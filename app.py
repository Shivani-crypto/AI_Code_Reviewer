import os
from flask import Flask
from dotenv import load_dotenv
from database import init_db
from routes import main_bp

# Load environment variables
load_dotenv()

# Initialize Database
init_db()

# Initialize Flask App
app = Flask(__name__)
app.secret_key = "elite_ai_architect_final"

# Register Blueprints
app.register_blueprint(main_bp)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
