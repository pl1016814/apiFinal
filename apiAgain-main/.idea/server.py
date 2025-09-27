import subprocess
import sys
def ensurePackage(pkgName, importName=None):
    try:
        __import__(importName or pkgName)
    except ImportError:
        print(f"{pkgName} not found, installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", pkgName])
        __import__(importName or pkgName)
ensurePackage("flask")
ensurePackage("Pillow", "PIL")

from flask import Flask, jsonify
from pathlib import Path
import json
import threading

app = Flask(__name__)
STATUS_FILE = Path(__file__).with_name("status.json")
_file_lock = threading.Lock()

def _read_status() -> dict:
    #loads full dictionary, if not there creates new one
    with _file_lock:
        if not STATUS_FILE.exists():
            defaults = {"right": False, "left": False, "up": False, "down": False, "play": False, "stop": False}
            STATUS_FILE.write_text(json.dumps(defaults))
            return defaults
        return json.loads(STATUS_FILE.read_text())

def _write_status(data: dict) -> None:
    #status dictionary goes to disk
    with _file_lock:
        STATUS_FILE.write_text(json.dumps(data))

def _get_flag(flag_name: str):
    #return boolean value
    data = _read_status()
    return data.get(flag_name)

def _toggle_flag(flag_name: str):
    """Flip a boolean flag in the status file. Returns the new boolean value, or None if missing."""
    data = _read_status()
    if flag_name not in data:
        return None
    data[flag_name] = not bool(data[flag_name])
    _write_status(data)
    return data[flag_name]

@app.route("/")
def root():
    return "Hello World"

@app.route("/check_status/<status>", methods=["GET"])
def check_status(status: str = None):
    #Returns boolean
    value = _get_flag(status)
    if value is None:
        # If missing key put 404
        return jsonify({"error": f"Unknown status key '{status}'"}), 404
    return jsonify({"status - ": value})

@app.route("/change_status/<status>", methods=["GET"])
def change_status(status: str = None):
    #Flips the boolean
    value = _toggle_flag(status)
    if value is None:
        return jsonify({"error": f"Unknown status key '{status}'"}), 404
    return jsonify({"status - ": value})

if __name__ == "__main__":
    #app.run(debug=True)
    app.run(port=5000)
