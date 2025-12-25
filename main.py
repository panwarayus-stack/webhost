import os
import subprocess
import time
import threading
from flask import Flask
import requests
import json

app = Flask(__name__)

APP_SCRIPT = "app.py"
CHECK_INTERVAL = 300  # 5 minutes
process = None
ngrok_process = None

def is_process_running(name):
    try:
        # Use pgrep to check if script is running
        output = subprocess.check_output(["pgrep", "-f", name])
        return bool(output.strip())
    except subprocess.CalledProcessError:
        return False

def start_app():
    global process
    print(f"Starting {APP_SCRIPT}...")
    process = subprocess.Popen(["python3", APP_SCRIPT])
    time.sleep(5)  # Wait for app to start
    start_ngrok()

def start_ngrok():
    global ngrok_process
    print("Starting ngrok...")
    # Start ngrok tunnel for port 5000
    ngrok_process = subprocess.Popen(["ngrok", "http", "5000"])
    print("ngrok started. Public URL will be available shortly...")
    time.sleep(5)  # Wait for ngrok to initialize
    get_ngrok_url()

def get_ngrok_url():
    try:
        response = requests.get("http://localhost:4040/api/tunnels")
        tunnels = response.json()["tunnels"]
        for tunnel in tunnels:
            if tunnel["proto"] == "https":
                print(f"Public URL: {tunnel['public_url']}")
                return tunnel['public_url']
    except Exception as e:
        print(f"Error getting ngrok URL: {e}")
    return None

def monitor_app():
    while True:
        if not is_process_running(APP_SCRIPT):
            print(f"{APP_SCRIPT} is not running. Restarting...")
            start_app()
        else:
            print(f"{APP_SCRIPT} is running.")
        
        # Check ngrok status every few cycles
        if time.time() % (CHECK_INTERVAL * 3) < CHECK_INTERVAL:
            public_url = get_ngrok_url()
            if public_url:
                print(f"Current public URL: {public_url}")
        
        time.sleep(CHECK_INTERVAL)

@app.route("/")
def status():
    running = is_process_running(APP_SCRIPT)
    public_url = get_ngrok_url()
    status_msg = f"{APP_SCRIPT} is {'running ✅' if running else 'not running ❌'}."
    if public_url:
        status_msg += f"<br>Public URL: <a href='{public_url}'>{public_url}</a>"
    return status_msg

@app.route("/url")
def get_url():
    public_url = get_ngrok_url()
    if public_url:
        return {"public_url": public_url}
    return {"error": "No public URL available"}, 404

if __name__ == "__main__":
    # Configure ngrok authtoken
    subprocess.run(["ngrok", "config", "add-authtoken", "34lVXvxJz835AFrPqxqTp84XOhC_JY25ohjGQExm1mzp92kA"])
    
    # Start monitor in background
    monitor_thread = threading.Thread(target=monitor_app)
    monitor_thread.daemon = True
    monitor_thread.start()

    # Start Flask app
    print("Starting monitor server on port 8000...")
    app.run(host="0.0.0.0", port=8000)