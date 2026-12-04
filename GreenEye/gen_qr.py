import os
import qrcode

# Thư mục lưu ảnh QR mới
OUTPUT_DIR = "static/qrcodes"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Chọn 1 trong 2 chế độ:
# - Để trống "" nếu dùng Phương án 1 (chỉ lưu ID cây: 1, 2, 3...)
# - Điền IP hiện tại nếu dùng Phương án 2 (VD: "http://192.168.24.222:5000/citizen_report.html?tree_id=")
BASE_URL = "http://192.168.24.222:5000/citizen_report.html?tree_id="

for tree_id in range(1, 6):  # Tạo QR cho cây 1 đến 5
    content = f"{BASE_URL}{tree_id}" if BASE_URL else str(tree_id)
    img = qrcode.make(content)
    img.save(os.path.join(OUTPUT_DIR, f"tree_{tree_id}.png"))
    print(f"Đã tạo: {OUTPUT_DIR}/tree_{tree_id}.png -> {content}")