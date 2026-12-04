# GreenEye – Hệ thống Quản lý Cây xanh Đô thị

**Đồ án Tổng hợp – Hướng Công nghệ Phần mềm (CO3103)**  
**Trường Đại học Bách Khoa – ĐHQG TP.HCM (HK261 – Nhóm 4 – L08)**

GreenEye là ứng dụng web hỗ trợ quản lý, theo dõi tình trạng cây xanh đô thị và tiếp nhận, điều phối, xử lý các sự cố cây xanh (nghiêng, gãy cành, sâu bệnh, nguy cơ ngã đổ...) thông qua bản đồ số tương tác và hệ thống thông báo thời gian thực.

---

## Thành viên thực hiện

| STT | Họ và tên | Vai trò chính |
| :-: | :--- | :--- |
| 1 | Nguyễn Phương Thảo Vy | Phân tích yêu cầu, Use Case, Tổng hợp báo cáo |
| 2 | Trần Hồng Anh | Thiết kế UI/UX (Figma), Activity Diagram, Frontend |
| 3 | Trần Khánh Duy | Sequence Diagram, Thiết kế UI/UX (Figma) |
| 4 | Trần Hoàng Bình An | Class Diagram, Thiết kế Database (ERD, Mapping, SQL) |
| 5 | Trần Gia Vỹ | Thiết kế UI/UX (Figma), Backend, Tích hợp & Kiểm thử |

---

## Tính năng chính

* **Khách (Guest):** Xem bản đồ số với các điểm đánh dấu (Marker) phân màu theo trạng thái cây, xem danh sách cây lân cận, xem chi tiết cây và gửi báo cáo sự cố nhanh không cần đăng nhập (hỗ trợ quét mã QR và tải ảnh minh chứng).
* **Công dân (Citizen):** Đăng ký/Đăng nhập bảo mật (JWT, quy tắc mật khẩu mạnh), gửi báo cáo sự cố, theo dõi lịch sử báo cáo cá nhân, hủy báo cáo khi đang ở trạng thái chờ tiếp nhận và nhận thông báo tiến độ thời gian thực.
* **Cán bộ quản lý (Staff):** Xem Dashboard thống kê tổng quan (biểu đồ Chart.js), quản lý danh sách toàn bộ cây xanh & cây cần xử lý, xem danh sách báo cáo mới trong 24h & báo cáo đã nhận, thực hiện tiếp nhận / từ chối / hoàn tất xử lý (kèm ảnh minh chứng sau xử lý).
* **Đồng bộ & Thời gian thực:** Tự động cập nhật màu Marker của cây trên bản đồ theo trạng thái xử lý và đẩy thông báo tức thời (Real-time Notification) bằng WebSocket (`Flask-SocketIO`) không cần tải lại trang.

---

## Công nghệ sử dụng

* **Frontend:** HTML5, CSS3 (Responsive Design), Vanilla JavaScript (ES6+), Leaflet.js (v1.9.4), Chart.js, `html5-qrcode`, Socket.IO Client (v4.7.5).
* **Backend:** Python 3, Flask, Flask-JWT-Extended, Flask-CORS, Flask-SocketIO, Werkzeug Security.
* **Cơ sở dữ liệu:** MySQL (`mysql-connector-python`) gồm 7 bảng (`User`, `Citizen`, `Staff`, `Tree`, `Incident_Report`, `Report_Status_History`, `Notification`) kèm 2 Trigger tự động.

---

## Cấu trúc thư mục

```text
L08_NHOM4_sourcecode/
├── GreenEyes.sql            # File CSDL MySQL (cấu trúc, dữ liệu mẫu & triggers)
├── README.md                # Tài liệu hướng dẫn cài đặt và vận hành
└── GreenEye/                # Thư mục mã nguồn chính
    ├── app.py               # Máy chủ Backend (Flask REST API & Socket.IO)
    ├── static/
    │   ├── css/             # Các tệp CSS (bao gồm responsive.css)
    │   ├── js/              # Các tệp JS (toast.js, notif_badge.js, ...)
    │   ├── images/          # Hình ảnh giao diện, icon Marker
    │   └── uploads/         # Lưu ảnh minh chứng do người dùng/cán bộ tải lên
    └── `*.html`).*       # Các trang giao diện HTML (Guest, Citizen, Staff)

---

## Hướng dẫn cài đặt và chạy dự án

### 1. Yêu cầu môi trường
* **Python 3.8+**
* **MySQL Server 8.0+** (hoặc MySQL Workbench)
* Trình duyệt web có kết nối Internet (để tải bản đồ nền Leaflet và các thư viện CDN).

### 2. Cài đặt Cơ sở dữ liệu (MySQL)
1. Mở **MySQL Workbench** hoặc **Terminal** và import file `GreenEyes.sql`:
   ```bash
   mysql -u root -p < GreenEyes.sql
   ```
   *(File đã bao gồm sẵn lệnh `CREATE DATABASE IF NOT EXISTS GreenEyes; USE GreenEyes;` cùng toàn bộ bảng, dữ liệu mẫu và trigger).*
2. Mở file `app.py` và cập nhật lại thông tin kết nối MySQL (nếu `user` hoặc `password` trên máy bạn khác cấu hình mặc định):
   ```python
   db_config = {
       'host': 'localhost',
       'user': 'root',
       'password': 'YOUR_MYSQL_PASSWORD',
       'database': 'GreenEyes'
   }
   ```

### 3. Cài đặt thư viện Python
Mở Terminal tại thư mục gốc của dự án và chạy lệnh:
```bash
pip install flask flask-cors flask-jwt-extended flask-socketio mysql-connector-python werkzeug
```

### 4. Khởi chạy hệ thống
Chạy máy chủ Flask bằng lệnh:
```bash
python3 app.py
```
Sau khi server khởi động thành công, mở trình duyệt và truy cập:
```text
http://127.0.0.1:5000
```

---

## 🔑 Tài khoản Demo có sẵn

Dữ liệu mẫu trong file `GreenEyes.sql` đã có sẵn 2 tài khoản để kiểm thử nhanh:

| Vai trò | Họ và tên | Số điện thoại (Đăng nhập) | Mật khẩu |
| :--- | :--- | :--- | :--- |
| **Cán bộ (Staff)** | Trần Tuyết Hương | `0764898905` | `123` |
| **Công dân (Citizen)** | Gia Vỹ Trần | `0909518975` | `456` |

*(Lưu ý: Bạn cũng có thể đăng ký tài khoản mới trực tiếp trên giao diện với quy tắc mật khẩu tối thiểu 6 ký tự, bao gồm ít nhất 1 chữ hoa, 1 chữ thường và 1 chữ số).*