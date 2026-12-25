import json
import os
import sys

if getattr(sys, 'frozen', False):
    # Nếu đang chạy bằng file .exe đã build
    BASE_DIR = os.path.dirname(sys.executable)
else:
    # Nếu đang chạy bằng file .py trong IDE
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CONFIG_FILE = os.path.join(BASE_DIR, 'config.json')

config_data = {}

def load_config():
    global config_data
    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            config_data = json.load(f)
    except Exception:
        config_data = {
            "groq_api_key": "",
            "ocr_api_key": "",
            "current_model": "openai/gpt-oss-120b",
            "custom_model": "",
            "capture_region": None
        }
        save_config()

def save_config():
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config_data, f, indent=4)

def get(key, default=""):
    return config_data.get(key, default)

def set_val(key, value):
    config_data[key] = value
    save_config()