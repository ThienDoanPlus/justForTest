import threading
import keyboard
from PIL import ImageGrab
import ctypes
import config_manager as cfg
import api_services as api
from ui_overlay import OverlayApp
from tray_menu import setup_tray

# ==========================================
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass
# ==========================================

# Khởi tạo UI
overlay = OverlayApp()


def handle_capture():
    if overlay.is_hidden: return

    overlay.update_text("..")

    def process_task():
        try:
            # Lấy vùng chụp từ config
            region = cfg.get("capture_region")

            # Nếu có vùng đã lưu, chụp theo vùng đó. Nếu không, chụp toàn màn hình.
            screenshot = ImageGrab.grab(bbox=region) if region else ImageGrab.grab()

            img_bytes = api.optimize_image_for_ocr(screenshot)
            extracted_text, error = api.perform_ocr(img_bytes)

            if error:
                overlay.update_text(error)
                return
            if not extracted_text:
                overlay.update_text("Trống")
                return

            answer = api.ask_groq(extracted_text)

            overlay.update_text(answer)
        except Exception as e:
            overlay.update_text("X")
            print(f"Lỗi: {e}")

    threading.Thread(target=process_task, daemon=True).start()


def toggle_model():
    current = cfg.get("current_model")
    # Đổi qua lại giữa 2 model xịn nhất của Groq hiện tại
    if current == "openai/gpt-oss-120b":
        cfg.set_val("current_model", "llama-3.3-70b-versatile")  # Hoặc "qwen/qwen3-32b" nếu Groq yêu cầu chuỗi này
    else:
        cfg.set_val("current_model", "openai/gpt-oss-120b")

    overlay.update_text(".")
    overlay.clear_text_after(2000)


def toggle_ui():
    overlay.toggle_visibility()

def start_selection_process():
    overlay.root.after(0, overlay.start_selection_mode)

if __name__ == "__main__":
    # 1. Load cấu hình
    cfg.load_config()

    # 2. Đăng ký phím tắt
    keyboard.add_hotkey('alt+k', handle_capture)
    keyboard.add_hotkey('ctrl+m', toggle_model)
    keyboard.add_hotkey('alt+j', toggle_ui)
    keyboard.add_hotkey('alt+s', start_selection_process)

    import tray_menu
    tray_menu.set_main_root(overlay.root)

    # 3. Chạy System Tray ở luồng phụ
    tray_thread = threading.Thread(target=tray_menu.setup_tray, daemon=True)
    tray_thread.start()

    # 4. Chạy UI ở luồng chính
    overlay.run()