from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import subprocess
import sys
import os

app = Flask(__name__, static_folder='.')
CORS(app)

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/solver')
def solver_ui():
    return send_from_directory('.', 'solver.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory('.', path)

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    url = data.get('url')
    username = data.get('username')
    password = data.get('password')
    captcha_key = data.get('captcha_key')

    if not url or not username or not password:
        return jsonify({"status": "error", "message": "Missing credentials"}), 400

    # Launch the agent as a separate process to avoid blocking and allow browser to stay open
    try:
        cmd = [sys.executable, "login_agent.py", url, username, password]
        if captcha_key:
            cmd.append(captcha_key)
        
        # Using Popen to start the process independently
        subprocess.Popen(cmd)
        
        return jsonify({"status": "success", "message": "Agent triggered successfully"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/solve', methods=['POST'])
def solve():
    data = request.json
    problem = data.get('problem')
    
    if not problem:
        return jsonify({"status": "error", "message": "Missing problem statement"}), 400

    try:
        # For now, we trigger the solver engine as a subprocess
        # In a real app, we'd stream the logs via WebSockets
        subprocess.Popen([sys.executable, "solver_engine.py", problem])
        return jsonify({"status": "success", "message": "Logic Engine initialized."})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    print("Agent Backend Server starting on http://localhost:5000")
    app.run(port=5000)
