import subprocess
import time
import requests

def setup_and_start():
    # Install requirements
    print("Installing requirements...")
    subprocess.run(["pip3", "install", "-r", "requirements.txt"])
    
    # Set ngrok authtoken
    print("Configuring ngrok...")
    subprocess.run(["ngrok", "config", "add-authtoken", "34lVXvxJz835AFrPqxqTp84XOhC_JY25ohjGQExm1mzp92kA"])
    
    # Start main monitor
    print("Starting application...")
    subprocess.run(["python3", "main.py"])

if __name__ == "__main__":
    setup_and_start()