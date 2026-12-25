import requests
import io
from PIL import Image
from groq import Groq
import config_manager as cfg


def optimize_image_for_ocr(screenshot):
    """
    Chuyển ảnh sang RGB và lưu dưới dạng JPEG chất lượng 80%
    để đảm bảo dung lượng luôn < 1MB.
    """
    if screenshot.mode != 'RGB':
        screenshot = screenshot.convert('RGB')

    img_byte_arr = io.BytesIO()

    # Lưu dạng JPEG thay vì PNG giúp giảm dung lượng đi 5-10 lần
    screenshot.save(img_byte_arr, format='JPEG', quality=80)
    return img_byte_arr.getvalue()


def perform_ocr(image_bytes):
    ocr_key = cfg.get("ocr_api_key")
    if not ocr_key:
        return None, "No OCR Key"

    try:
        url = 'https://api.ocr.space/parse/image'
        payload = {
            'apikey': ocr_key,
            'language': 'vnm',
            'isOverlayRequired': False,
            'scale': True,
            'ocrengine': 2
        }
        files = {'file': ('screenshot.jpg', image_bytes, 'image/jpeg')}

        print("DEBUG: Đang gửi ảnh lên OCR.space...")
        response = requests.post(url, files=files, data=payload, timeout=30)
        result = response.json()

        if result.get('IsErroredOnProcessing') == False:
            parsed_text = result['ParsedResults'][0]['ParsedText']
            print(f"DEBUG: OCR Thành công. Text nhận được: {parsed_text[:5000]}...")
            return parsed_text.strip(), None
        else:
            error_msgs = result.get('ErrorMessage', ['Không rõ nguyên nhân'])
            print("\n" + "="*30)
            print("CHI TIẾT LỖI:")
            print(f"- Mã lỗi / Thông báo: {error_msgs}")
            print(f"- Phản hồi gốc (Raw JSON): {response.text}")
            print("="*30 + "\n")
            return None, "F"
    except Exception as e:
        print(f"Lỗi gọi API OCR: {e}")
        return None, "OCR Err"


def ask_groq(text_content):
    api_key = cfg.get("groq_api_key")
    if not api_key:
        return "No Groq Key"

    try:
        client = Groq(api_key=api_key)
        model_name = cfg.get("current_model", "openai/gpt-oss-120b")

        if model_name == "custom" and cfg.get("custom_model"):
            model_name = cfg.get("custom_model")

        prompt = f"""Bạn là chuyên gia giải trắc nghiệm. Dưới đây là nội dung câu hỏi được trích xuất từ ảnh:
        "{text_content}"
        Nhiệm vụ của bạn là tìm đáp án đúng. CHỈ TRẢ LỜI BẰNG 1 KÝ TỰ DUY NHẤT là a, b, c, hoặc d. Tuyệt đối không giải thích, không thêm dấu chấm câu."""

        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            model=model_name,
            temperature=0.1,
        )

        usage = chat_completion.usage
        if usage:
            prompt_tokens = usage.prompt_tokens
            completion_tokens = usage.completion_tokens
            total_tokens = usage.total_tokens

            print("\n" + "=" * 40)
            print("THỐNG KÊ TOKEN (GROQ):")
            print(f"- Token câu hỏi (Prompt):     {prompt_tokens}")
            print(f"- Token câu trả lời (Output): {completion_tokens}")
            print(f"- Tổng Token sử dụng:         {total_tokens}")
            print("=" * 40 + "\n")

        raw_content = chat_completion.choices[0].message.content
        finish_reason = chat_completion.choices[0].finish_reason

        print("\n" + "=" * 40)
        print("DEBUG GROQ API:")
        print(f"- Model đang gọi: {model_name}")
        print(f"- Raw Content nhận được: '{raw_content}'")
        print(f"- Độ dài Raw Content: {len(raw_content) if raw_content else 0} ký tự")
        print(f"- Finish Reason (Lý do dừng): {finish_reason}")
        print("=" * 40 + "\n")

        result = raw_content.strip().lower()

        if result and result[0] in ['a', 'b', 'c', 'd']:
            return result[0]
        return result[0]

    except Exception as e:
        print(f"Lỗi Groq AI: {e}")
        return "F"