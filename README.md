# Video Translator 中文 → Tiếng Việt (Render)

## Tệp cần có ở thư mục gốc GitHub
- `app.py`
- `index.html`
- `requirements.txt`
- `Dockerfile`

Bản này đã để `index.html` ở thư mục gốc để dễ tải từng tệp lên GitHub bằng điện thoại. Không cần thư mục `static` hoặc file `.bat`.

## Deploy trên Render
1. Tạo tài khoản Render và kết nối GitHub repository.
2. Chọn New → Web Service, chọn repository này.
3. Chọn Runtime: Docker.
4. Deploy. Dockerfile sẽ cài FFmpeg và các thư viện cần thiết.

Lưu ý: mô hình Whisper được tải ở lần chạy đầu; dịch văn bản cần Internet. Gói dịch vụ miễn phí có thể thiếu RAM/CPU hoặc ngủ khi không dùng, nên video dài có thể xử lý chậm hoặc thất bại. Không tải video riêng tư/nhạy cảm lên máy chủ công cộng.
