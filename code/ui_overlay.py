import tkinter as tk
import config_manager as cfg
from PIL import ImageGrab, ImageTk  # <--- THÊM DÒNG NÀY

class OverlayApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.wm_attributes("-topmost", True)

        self.root.attributes("-alpha", 0.1  )

        # Màu tàng hình cho cửa sổ chính
        transparent_color = '#FF00FF'
        self.root.config(bg=transparent_color)
        self.root.wm_attributes("-transparentcolor", transparent_color)

        self.root.geometry("+50-80")
        self.is_hidden = False

        self.drag_start_x = 0
        self.drag_start_y = 0

        # 1. TRẠNG THÁI CHỜ: Một hình vuông cực nhỏ (3x3 pixels) màu xám
        self.idle_dot = tk.Frame(self.root, bg="#555555", width=3, height=3)
        self.idle_dot.pack()  # Mặc định khi bật app lên sẽ hiện cái chấm này

        # 2. TRẠNG THÁI CÓ CHỮ: Label nền trắng nhạt, chữ xám
        self.label = tk.Label(
            self.root,
            text="",
            font=("Arial", 14, "bold"),
            fg="#555555",
            bg="#F5F5F5",
            padx=6,
            pady=2,
            cursor = "fleur"
        )

        for widget in (self.idle_dot, self.label):
            widget.bind("<ButtonPress-1>", self.on_drag_start)
            widget.bind("<B1-Motion>", self.on_drag_motion)

    def on_drag_start(self, event):
        # Lưu lại tọa độ chuột so với góc của Widget khi vừa click xuống
        self.drag_start_x = event.x
        self.drag_start_y = event.y

    def on_drag_motion(self, event):
        # Tính toán vị trí mới của cửa sổ
        x = self.root.winfo_x() - self.drag_start_x + event.x
        y = self.root.winfo_y() - self.drag_start_y + event.y
        # Cập nhật vị trí mới
        self.root.geometry(f"+{x}+{y}")

    def update_text(self, text):
        if not text:
            # Nếu text rỗng -> Ẩn Label, Hiện lại cái chấm nhỏ 3x3px
            self.root.after(0, self.label.pack_forget)
            self.root.after(0, self.idle_dot.pack)
        else:
            # Nếu có text -> Ẩn chấm nhỏ, Hiện Label và cập nhật chữ
            self.root.after(0, self.idle_dot.pack_forget)
            self.root.after(0, self.label.pack)
            self.root.after(0, lambda: self.label.config(text=text))

    def clear_text_after(self, ms):
        # Sau ms mili-giây, gọi update_text("") để nó quay về trạng thái chấm nhỏ
        self.root.after(ms, lambda: self.update_text(""))

    def toggle_visibility(self):
        self.is_hidden = not self.is_hidden
        if self.is_hidden:
            self.root.withdraw()
        else:
            self.root.deiconify()

    def run(self):
        self.root.mainloop()

    def start_selection_mode(self):
        # Chặn lỗi spam phím
        if hasattr(self, 'selection_window') and self.selection_window and self.selection_window.winfo_exists():
            return

        self.selection_window = tk.Toplevel(self.root)
        self.selection_window.overrideredirect(True)
        self.selection_window.attributes("-topmost", True)

        screen_width = self.selection_window.winfo_vrootwidth()
        screen_height = self.selection_window.winfo_vrootheight()
        self.selection_window.geometry(f"{screen_width}x{screen_height}+0+0")

        # --- KỸ THUẬT SNIPPING TOOL: Lấy ảnh màn hình làm nền ---
        # Chụp màn hình hiện tại
        screenshot = ImageGrab.grab()
        # Chuyển ảnh sang định dạng Tkinter có thể đọc (PHẢI CÓ self. phía trước để không bị xóa bộ nhớ)
        self.bg_image = ImageTk.PhotoImage(screenshot)

        self.canvas = tk.Canvas(self.selection_window, cursor="cross", highlightthickness=0, borderwidth=0)
        self.canvas.pack(fill="both", expand=True)

        # Dán ảnh nền lên Canvas
        self.canvas.create_image(0, 0, image=self.bg_image, anchor="nw")
        # ---------------------------------------------------------

        self.abs_start_x = None
        self.abs_start_y = None

        self.canvas.bind("<ButtonPress-1>", self.on_mouse_press)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_release)

        self.selection_window.focus_force()

    def on_mouse_press(self, event):

        # TỌA ĐỘ TUYỆT ĐỐI GỐC CỦA MÀN HÌNH (dùng để cắt ảnh cho chính xác 100%)
        self.abs_start_x = event.x_root
        self.abs_start_y = event.y_root

    def on_mouse_release(self, event):
        # Lấy tọa độ tuyệt đối khi nhả chuột
        abs_end_x = event.x_root
        abs_end_y = event.y_root

        # Tính toán hình chữ nhật dựa trên tọa độ màn hình thực tế
        x1 = min(self.abs_start_x, abs_end_x)
        y1 = min(self.abs_start_y, abs_end_y)
        x2 = max(self.abs_start_x, abs_end_x)
        y2 = max(self.abs_start_y, abs_end_y)

        # Lưu vùng đã chọn
        capture_region = (int(x1), int(y1), int(x2), int(y2))
        cfg.set_val("capture_region", capture_region)
        print(f"DEBUG: Vùng chụp CHUẨN đã được lưu: {capture_region}")

        # Đóng cửa sổ chọn vùng
        self.selection_window.destroy()