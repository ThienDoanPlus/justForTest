import pystray
from PIL import Image
import tkinter as tk
from tkinter import simpledialog
import os
import sys
import config_manager as cfg

def get_asset_path(relative_path):
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS # Thư mục giải nén tạm của PyInstaller
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)

ICON_FILE = get_asset_path('icon.ico')

main_root = None

def set_main_root(root):
    global main_root
    main_root = root

def ask_string_and_save(title, prompt, config_key):
    if not main_root: return

    # Tạo một cửa sổ ẩn nổi lên trên cùng để chứa hộp thoại
    top = tk.Toplevel(main_root)
    top.withdraw()
    top.attributes("-topmost", True)

    result = simpledialog.askstring(title, prompt, parent=top)
    top.destroy()

    if result is not None:
        cfg.set_val(config_key, result)
        if config_key == "custom_model":
            cfg.set_val("current_model", "custom")
        print(f"Đã cập nhật {config_key} thành công!")


def change_api_key(icon, item):
    main_root.after(0, lambda: ask_string_and_save("API Key", "Nhập Groq API Key:", "groq_api_key"))

def change_ocr_key(icon, item):
    main_root.after(0, lambda: ask_string_and_save("OCR Key", "Nhập OCR.space API Key:", "ocr_api_key"))

def change_custom_model(icon, item):
    main_root.after(0, lambda: ask_string_and_save("Custom Model", "Nhập mã code Model (VD: gemma2-9b-it):", "custom_model"))

def quit_app(icon, item):
    icon.stop()
    os._exit(0)

def setup_tray():
    try:
        image = Image.open(ICON_FILE)
    except:
        image = Image.new('RGB', (64, 64), color='red')

    menu = pystray.Menu(
        pystray.MenuItem('Groq Key', change_api_key),
        pystray.MenuItem('OCR Key', change_ocr_key),
        pystray.MenuItem('Model', change_custom_model),
        pystray.MenuItem('Exit', quit_app)
    )
    icon = pystray.Icon("Rlijat", image, "Rlitjat", menu)
    icon.run()