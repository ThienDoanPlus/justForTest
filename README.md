# JustATest (Rlitjat)
**Relax, It's just a Test**

JustATest là một công cụ hỗ trợ giải trắc nghiệm ngầm trên Desktop. Ứng dụng cho phép bạn chọn một vùng trên màn hình, chụp ảnh, trích xuất văn bản bằng OCR và gửi cho AI (Groq) để lấy đáp án chính xác (A, B, C hoặc D). Ứng dụng chạy ngầm với giao diện "tàng hình" (chỉ là một dấu chấm 3x3 pixel) và điều khiển hoàn toàn bằng phím tắt.

---

## 1. Tính năng nổi bật

*   **Tàng hình (Stealth UI):** Giao diện mặc định chỉ là một dấu chấm nhỏ 3x3 pixel trên màn hình, không làm phiền tầm nhìn.
*   **Chọn vùng thông minh:** Cho phép khoanh vùng câu hỏi (chỉ chụp vùng cần thiết) giúp tăng tốc độ xử lý và độ chính xác.
*   **Tốc độ siêu nhanh:** Kết hợp **OCR.space** (trích xuất chữ) và **Groq API** (LLM tốc độ cao nhất hiện nay) để đưa ra kết quả tức thì.
*   **Điều khiển bằng Hotkey:** Không cần click chuột, mọi thao tác (chụp, đổi model, ẩn/hiện) đều dùng phím tắt toàn cục.
*   **System Tray:** Chạy ngầm dưới khay hệ thống, dễ dàng thay đổi API Key và Model mà không cần sửa file code.

---

## 2. Công nghệ và Thư viện (Tech Stack)

*   **Ngôn ngữ:** Python 3.10+
*   **Giao diện & Overlay:** `tkinter` (Tích hợp sẵn, tạo overlay tàng hình và cửa sổ chọn vùng).
*   **System Tray:** `pystray` (Tạo icon dưới góc phải màn hình).
*   **Lắng nghe phím ngầm:** `keyboard` (Bắt phím tắt không cướp focus).
*   **Xử lý ảnh:** `Pillow` (`PIL.ImageGrab` chụp màn hình, nén JPEG tối ưu dung lượng).
*   **Gọi API:** `requests` (Gửi ảnh lên OCR.space).
*   **AI Model:** `groq` (SDK chính thức của Groq để gọi các model LLM).

**Lệnh cài đặt thư viện:**
```bash
pip install pystray keyboard pillow requests groq
```

---

## 3. Hướng dẫn sử dụng

### Bước 1: Chuẩn bị API Keys
Bạn cần có 2 API Key miễn phí để ứng dụng hoạt động:
1.  **OCR.space API Key:** Đăng ký tại [ocr.space](https://ocr.space/OCRAPI) để lấy key trích xuất hình ảnh thành chữ.
2.  **Groq API Key:** Đăng ký tại [console.groq.com](https://console.groq.com/) để lấy key AI.

### Bước 2: Thiết lập ứng dụng
1. Chạy file `main.py`.
2. Dưới góc phải màn hình (System Tray), tìm icon của ứng dụng (Rlitjat), click chuột phải:
   * Chọn **Groq Key** và dán API Key của Groq vào.
   * Chọn **OCR Key** và dán API Key của OCR.space vào.
   *(Key sẽ được lưu tự động vào file `config.json`)*

### Bước 3: Các Phím tắt (Hotkeys) thao tác
| Phím tắt | Chức năng | Mô tả chi tiết |
| :--- | :--- | :--- |
| **`Alt + S`** | **Chọn vùng chụp** | Làm mờ màn hình, dùng chuột kéo thả một khung chữ nhật bao quanh khu vực chứa câu hỏi trắc nghiệm. |
| **`Alt + K`** | **Giải bài** | Chụp lại vùng đã chọn (hoặc toàn màn hình nếu chưa chọn), gửi lên OCR và AI. Kết quả (A, B, C, D) sẽ hiện lên màn hình. |
| **`Ctrl + M`** | **Đổi Model AI** | Chuyển đổi qua lại giữa các model của Groq (Mặc định là `openai/gpt-oss-120b` và `qwen/qwen3-32b`). |
| **`Alt + J`** | **Ẩn/Hiện UI** | Tắt/Bật hoàn toàn dấu chấm nhỏ hoặc kết quả đang hiển thị trên màn hình. |

---

## 4. Luồng hoạt động của hệ thống (Workflow)

1. **Bấm `Alt + K`**: Giao diện hiện `".."` báo hiệu đang xử lý.
2. **Chụp ảnh**: Ứng dụng dùng `Pillow` chụp vùng đã định vị, chuyển sang hệ màu RGB và nén thành JPEG (quality=80) để giảm dung lượng xuống dưới 1MB.
3. **OCR Processing**: Gửi ảnh dạng byte lên `api.ocr.space`. Nhận về đoạn text chứa nội dung câu hỏi.
4. **AI Processing**: Gửi đoạn text vừa nhận được qua **Groq API** kèm theo System Prompt: *"Bạn là chuyên gia giải trắc nghiệm... CHỈ TRẢ LỜI BẰNG 1 KÝ TỰ DUY NHẤT"*.
5. **Hiển thị**: Lấy ký tự đầu tiên của kết quả (a, b, c, d) và hiển thị lên Overlay. Sau vài giây, kết quả biến mất và trả lại dấu chấm tàng hình.

---

## 5. Cấu trúc thư mục

```text
D:\JustATest\
│
├── README.md            # File hướng dẫn này
└── code/                # Thư mục chứa mã nguồn
    ├── main.py          # File chạy chính, quản lý luồng và hotkeys
    ├── api_services.py  # Logic xử lý ảnh, gọi API OCR và Groq
    ├── config_manager.py# Quản lý đọc/ghi file config.json
    ├── tray_menu.py     # Quản lý icon dưới khay hệ thống (System Tray)
    ├── ui_overlay.py    # Giao diện Tkinter (Overlay tàng hình & Chọn vùng)
    ├── config.json      # (Tự động sinh) Lưu trữ API Keys, Model, Tọa độ vùng
    └── icon.ico         # Icon của ứng dụng
```

---

## 6. Đóng gói thành file EXE (Build)

Để mang ứng dụng sang máy khác sử dụng mà không cần cài đặt Python, hãy dùng `PyInstaller`.

Mở terminal tại thư mục `code` và chạy lệnh sau:

```bash
pyinstaller --noconfirm --onedir --windowed --icon "icon.ico" "main.py"
```

**Lưu ý:**
* Cờ `--windowed` (hoặc `-w`) rất quan trọng để ẩn cửa sổ console (màu đen) khi chạy ứng dụng.
* Khuyên dùng `--onedir` (tạo ra 1 thư mục) thay vì `--onefile` (1 file duy nhất) để ứng dụng khởi động nhanh hơn, không bị delay giải nén ngầm.