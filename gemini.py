
from flask import Flask, request, jsonify
from google import genai
from PIL import Image
import io

app = Flask(__name__)

# --- CẤU HÌNH ---
API_KEY = "AIzaSyDDnS0c2MiJ2ovsTSzrkkIpPDT8teW3Nw4" 
MODEL_NAME = "gemini-2.5-flash" # Model hỗ trợ đa phương thức ổn định nhất

client = genai.Client(api_key=API_KEY)

@app.route("/ask", methods=["POST"])
def ask_gemini():
    try:
        # 🔥 FIX LỖI 500: Lấy message từ Form-data
        user_message = request.form.get("message")
        
        # 🔥 Nhận file ảnh từ request.files
        image_file = request.files.get("image")

        if not user_message and not image_file:
            return jsonify({"status": "error", "message": "Thiếu nội dung tin nhắn hoặc hình ảnh"}), 400

        # --- CHUẨN BỊ NỘI DUNG GỬI SANG GEMINI ---
        contents = []
        
        # 1. Thêm tin nhắn văn bản (Prompt hệ thống + Lời nhắn user)
        if user_message:
            contents.append(user_message)
            
        # 2. Thêm dữ liệu hình ảnh nếu có
        if image_file:
            image_bytes = image_file.read()
            img = Image.open(io.BytesIO(image_bytes))
            contents.append(img)

        # --- GỌI GOOGLE GEMINI ---
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=contents
        )

        # Trả về kết quả cho Spring Boot
        return jsonify({
            "status": "success",
            "reply": response.text
        })

    except Exception as e:
        print(f"❌ Lỗi xử lý AI: {str(e)}") 
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == "__main__":
    print(f"🚀 AI Server đang chạy tại: http://127.0.0.1:5000/ask")
    app.run(debug=True, port=5000)