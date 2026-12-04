import re
import os
from datetime import datetime, timedelta
from werkzeug.utils import secure_filename
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity, get_jwt
app = Flask(__name__)
CORS(app)

from flask_socketio import SocketIO, join_room

socketio = SocketIO(app, cors_allowed_origins="*")

@socketio.on('join')
def on_join(data):
    user_id = data.get('user_id')
    if user_id:
        join_room(f"user_{user_id}")

app.config['JWT_SECRET_KEY'] = 'GreenEye_Secret_Key_DATH_2026'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)
jwt = JWTManager(app)
# Cấu hình lưu trữ ảnh Upload
UPLOAD_FOLDER = 'static/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

db_config = {
    'host': '127.0.0.1',
    'user': 'root',
    'password': 'MatKhauMoi123!',
    'database': 'GreenEyes'
}

#Hàm kiểm tra xem mật khẩu có đúng quy định không (ít nhất 6 kí tự, có ít nhất 1 chữ hoa, 1 chữ thường, 1 chữ số)
def is_valid_password(pw):
    return bool(re.match(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{6,}$', pw or ''))

# Hàm đồng bộ cột tree_status (dạng "1,4" hoặc "0") dựa trên các báo cáo đang mở (status 0 hoặc 1)
def sync_tree_status(conn, tree_id):
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT description FROM Incident_Report
            WHERE tree_id = %s AND report_status = 1
        """, (tree_id,))
        active_reports = cursor.fetchall()

        status_codes = set()
        for r in active_reports:
            desc = (r.get('description') or '').lower()
            if 'sâu bệnh' in desc:
                status_codes.add('1')
            elif 'hư hại kết cấu' in desc:
                status_codes.add('2')
            elif 'nguy hiểm' in desc:
                status_codes.add('3')
            elif 'qr' in desc:
                status_codes.add('4')
            else:
                status_codes.add('5')  # Sự cố khác

        new_tree_status = ','.join(sorted(status_codes)) if status_codes else '0'
        cursor.execute("UPDATE Tree SET tree_status = %s WHERE tree_id = %s", (new_tree_status, tree_id))
    finally:
        cursor.close()

# Hàm tạo thông báo cho 1 người dùng cụ thể
# Hàm tạo thông báo cho 1 người dùng cụ thể
def create_notification(conn, user_id, report_id, title, message):
    cursor = conn.cursor()
    try:
        created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cursor.execute("""
            INSERT INTO Notification (user_id, report_id, title, message, is_read, created_at)
            VALUES (%s, %s, %s, %s, 0, %s)
        """, (user_id, report_id, title, message, created_at))

        # Bắn tín hiệu real-time tới đúng tài khoản nhận thông báo
        socketio.emit('new_notification', {
            'title': title,
            'message': message,
            'report_id': report_id
        }, room=f"user_{user_id}")
    finally:
        cursor.close()

# Hàm gửi thông báo cho tất cả Staff (khi có báo cáo mới)
def notify_all_staff(conn, report_id, title, message):
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT user_id FROM User WHERE role = 'Staff'")
        staff_list = cursor.fetchall()
        for staff in staff_list:
            create_notification(conn, staff['user_id'], report_id, title, message)
    finally:
        cursor.close()

#API lấy thông tin cây
@app.route('/api/trees', methods=['GET'])
def get_trees():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT tree_id, latitude, longitude, tree_species_id, tree_status FROM Tree")
        trees = cursor.fetchall()
        return jsonify(trees)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

#API đăng ký
@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    phone = data.get('phone')
    fullname = data.get('fullname')
    password = data.get('password')
    role = data.get('role', 'Citizen') 

    if not phone or not fullname or not password:
        return jsonify({"error": "Thiếu thông tin bắt buộc"}), 400
    if not is_valid_password(password): 
        return jsonify({'error': 'Mật khẩu phải tối thiểu 6 kí tự, có ít nhất 1 chữ hoa, 1 chữ thường và 1 chữ số!'}), 400

    hashed_pw = generate_password_hash(password)

    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        
        # Kiểm tra số điện thoại đã tồn tại chưa
        cursor.execute("SELECT phone FROM User WHERE phone = %s", (phone,))
        existing_user = cursor.fetchone()
        
        if existing_user:
            return jsonify({"error": "Số điện thoại này đã được đăng ký tài khoản. Vui lòng sử dụng số điện thoại khác hoặc đăng nhập."}), 409
        
        cursor.execute(
            "INSERT INTO User (fullname, phone, password_hash, role) VALUES (%s, %s, %s, %s)",
            (fullname, phone, hashed_pw, role)
        )
        new_user_id = cursor.lastrowid 

        if role == 'Citizen':
            cursor.execute("INSERT INTO Citizen (user_id) VALUES (%s)", (new_user_id,))
        elif role == 'Staff':
            cursor.execute("INSERT INTO Staff (user_id) VALUES (%s)", (new_user_id,))
            
        conn.commit()
        return jsonify({"message": "Đăng ký thành công!"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

#API đăng nhập
@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    phone = data.get('phone')
    password = data.get('password')

    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM User WHERE phone = %s", (phone,))
        user = cursor.fetchone()

        if user and check_password_hash(user['password_hash'], password):
            
            access_token = create_access_token(
                identity=str(user['user_id']),
                additional_claims={'role': user['role']}
            )
            return jsonify({
                "message": "Đăng nhập thành công",
                "access_token": access_token,
                "role": user['role']
            }), 200
        else:
            return jsonify({"error": "Sai số điện thoại hoặc mật khẩu"}), 401
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

@app.route('/api/profile', methods=['GET'])
@jwt_required()
def get_profile():
    try:
        # Lấy user_id từ Token
        current_user_id = get_jwt_identity() 
        claims = get_jwt()
        current_role = claims.get('role')

        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        
        # Truy vấn lấy toàn bộ thông tin từ bảng User
        cursor.execute("SELECT user_id, fullname, phone, email, role, gender, birth_date FROM User WHERE user_id = %s", (current_user_id,))
        user_info = cursor.fetchone()
        
        if not user_info:
            return jsonify({"error": "Không tìm thấy người dùng"}), 404
            
        # Format lại ngày sinh - chuyển datetime.date thành chuỗi YYYY-MM-DD
        if user_info.get('birth_date'):
            user_info['birth_date'] = user_info['birth_date'].strftime('%Y-%m-%d')

        return jsonify({
            "message": f"Chào mừng {current_role}",
            "user_info": user_info
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

# API Gửi báo cáo sự cố (UC-11)
@app.route('/api/reports', methods=['POST'])
@jwt_required(optional=True) # Cho phép cả Khách (không Token) và Công dân (có Token)
def submit_report():
    # Lấy thông tin user nếu có đính kèm Token hợp lệ
    current_user_id = get_jwt_identity()
    
   
    tree_id = request.form.get('tree_id')
    description = request.form.get('description')
    guest_name = request.form.get('guest_name')
    guest_phone = request.form.get('guest_phone')
    
    # Kiểm tra tính hợp lệ của File ảnh
    if 'image' not in request.files:
        return jsonify({"error": "Thiếu hình ảnh minh chứng"}), 400
    file = request.files['image']
    if file.filename == '':
        return jsonify({"error": "Chưa chọn file ảnh"}), 400
        
    if not tree_id:
        return jsonify({"error": "Thiếu mã cây (tree_id)"}), 400

    # Phân luồng: Nếu là Khách thì bắt buộc nhập Tên và SĐT
    citizen_id = None
    if current_user_id:
        citizen_id = current_user_id
    else:
        if not guest_name or not guest_phone:
            return jsonify({"error": "Khách vãng lai cần nhập Họ tên và Số điện thoại"}), 400

    # Lưu file ảnh vào thư mục static/uploads
    filename = secure_filename(file.filename)
    unique_filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{filename}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
    file.save(filepath)
    visual_evidence = f"/static/uploads/{unique_filename}"

    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        
        # 1. Xác thực ID cây có tồn tại trong hệ thống không
        cursor.execute("SELECT tree_id FROM Tree WHERE tree_id = %s", (tree_id,))
        if not cursor.fetchone():
            return jsonify({"error": "Mã cây không tồn tại"}), 404

        # 2. Lưu đơn báo cáo (Trạng thái mặc định: 0 - Chờ tiếp nhận)
        created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cursor.execute("""
            INSERT INTO Incident_Report 
            (tree_id, visual_evidence, description, guest_name, guest_phone, citizen_id, report_status, created_at) 
            VALUES (%s, %s, %s, %s, %s, %s, 0, %s)
        """, (tree_id, visual_evidence, description, guest_name, guest_phone, citizen_id, created_at))
        
        sync_tree_status(conn, tree_id)

        new_report_id = cursor.lastrowid

        # Thông báo cho Citizen (nếu đã đăng nhập, không phải Khách)
        if citizen_id:
            create_notification(
                conn, citizen_id, new_report_id,
                "Gửi báo cáo thành công",
            f"Báo cáo #{new_report_id} cho cây #{tree_id} đã được gửi và đang chờ cán bộ tiếp nhận."
            )

        # Thông báo cho tất cả Staff có báo cáo mới
        notify_all_staff(
            conn, new_report_id,
            "Có báo cáo sự cố mới",
            f"Báo cáo #{new_report_id} vừa được gửi cho cây #{tree_id}. Vui lòng kiểm tra và tiếp nhận."
        )

        conn.commit()
        return jsonify({"message": "Gửi báo cáo thành công!", "report_id": cursor.lastrowid}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

# API lấy báo cáo của công dân
@app.route('/api/my_reports', methods=['GET'])
@jwt_required()
def get_my_reports():
    try:
        current_user_id = get_jwt_identity()
        
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        
        # Truy vấn các báo cáo do user này gửi (cột citizen_id)
        cursor.execute("""
            SELECT report_id, tree_id, description, report_status as status, created_at 
            FROM Incident_Report 
            WHERE citizen_id = %s 
            ORDER BY created_at DESC
        """, (current_user_id,))
        
        reports = cursor.fetchall()
        return jsonify(reports), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()



# API Xem chi tiết 1 báo cáo
@app.route('/api/reports/<int:report_id>', methods=['GET'])
@jwt_required()
def get_report_detail(report_id):
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        role = claims.get('role')
        
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        
        # Nếu là Staff, cho phép xem mọi báo cáo (không cần lọc citizen_id). 
        if role == 'Staff':
            cursor.execute('''
                SELECT r.report_id, r.tree_id, r.description, r.visual_evidence, 
                       r.report_status as status, r.created_at, r.guest_name, r.guest_phone,
                       u.fullname, u.phone, u.email
                FROM Incident_Report r
                LEFT JOIN User u ON r.citizen_id = u.user_id
                WHERE r.report_id = %s
            ''', (report_id,))
        else:
            # Nếu là Citizen, chỉ được xem báo cáo của chính mình
            cursor.execute('''
                SELECT r.report_id, r.tree_id, r.description, r.visual_evidence, 
                       r.report_status as status, r.created_at, r.guest_name, r.guest_phone,
                       u.fullname, u.phone, u.email
                FROM Incident_Report r
                LEFT JOIN User u ON r.citizen_id = u.user_id
                WHERE r.report_id = %s AND r.citizen_id = %s
            ''', (report_id, current_user_id))
        
        report = cursor.fetchone()
        if not report:
            return jsonify({"error": "Không tìm thấy báo cáo hoặc không có quyền truy cập"}), 404
            
        return jsonify(report), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

# API Huỷ báo cáo
@app.route('/api/reports/<int:report_id>', methods=['DELETE'])
@jwt_required()
def cancel_report(report_id):
    try:
        current_user_id = get_jwt_identity()
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        
        # Kiểm tra trạng thái báo cáo
        cursor.execute("SELECT report_status, tree_id FROM Incident_Report WHERE report_id = %s AND citizen_id = %s", (report_id, current_user_id))
        report = cursor.fetchone()
        
        if not report:
            return jsonify({"error": "Không tìm thấy báo cáo"}), 404
            
        if int(report['report_status']) != 0:
            return jsonify({"error": "Chỉ có thể huỷ báo cáo đang ở trạng thái Chờ tiếp nhận"}), 400
            
                
        cursor.execute("UPDATE Incident_Report SET report_status = 4 WHERE report_id = %s", (report_id,))
        
        # Ghi nhận vào bảng history
        updated_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        cursor.execute("""
            INSERT INTO Report_Status_History (change_time, reason, report_id, old_status, new_status, user_id) 
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (updated_at, 'Citizen tự huỷ đơn', report_id, 0, 4, current_user_id))
        
        
        sync_tree_status(conn, report['tree_id'])

        create_notification(
            conn, current_user_id, report_id,
            "Đã huỷ báo cáo",
            f"Bạn đã huỷ báo cáo #{report_id} cho cây #{report['tree_id']}."
        )

        conn.commit()
        
        return jsonify({"message": "Đã huỷ báo cáo thành công"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()


# API Xem chi tiết 1 cây
@app.route('/api/trees/<tree_id>', methods=['GET'])
def get_tree_detail(tree_id):
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        # Lấy thông tin cây 
        cursor.execute("SELECT * FROM Tree WHERE tree_id = %s", (tree_id,))
        tree = cursor.fetchone()
        
        if not tree:
            return jsonify({"error": "Không tìm thấy thông tin cây"}), 404
            
        return jsonify(tree), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()


# API Cập nhật Thông tin cá nhân
@app.route('/api/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    try:
        current_user_id = get_jwt_identity()
        data = request.json
        
        fullname = data.get('fullname')
        gender = data.get('gender')
        birth_date = data.get('birth_date')
        email = data.get('email')
        
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        
        # Cập nhật thông tin vào bảng User
        
        cursor.execute('''
            UPDATE User 
            SET fullname = %s, gender = %s, birth_date = %s, email = %s
            WHERE user_id = %s
        ''', (fullname, gender, birth_date, email, current_user_id))
        
        conn.commit()
        return jsonify({"message": "Cập nhật thông tin cá nhân thành công!"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()


# API Xem toàn bộ danh sách báo cáo (Dành cho Staff)
@app.route('/api/all_reports', methods=['GET'])
@jwt_required()
def get_all_reports():
    try:
        current_user_id = get_jwt_identity() 
        claims = get_jwt()
        if claims.get('role') != 'Staff':
            return jsonify({"error": "Không có quyền truy cập"}), 403
            
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        
        # Truy vấn lấy tất cả báo cáo
        cursor.execute('''
            SELECT report_id, tree_id, description, report_status as status, created_at 
            FROM Incident_Report 
            ORDER BY created_at DESC
        ''')
        
        reports = cursor.fetchall()
        return jsonify(reports), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

# API Cập nhật trạng thái báo cáo (Dành cho Staff)
@app.route('/api/reports/<int:report_id>/status', methods=['PUT'])
@jwt_required()
def update_report_status(report_id):
    try:
        current_user_id = get_jwt_identity() 
        claims = get_jwt()
        if claims.get('role') != 'Staff':
            return jsonify({"error": "Không có quyền thực hiện thao tác này"}), 403
            
        data = request.json
        new_status = data.get('status')
        
        # Chỉ chấp nhận status 1 (Nhận) hoặc 3 (Từ chối) ở bước này
        if new_status not in [1, 3]:
            return jsonify({"error": "Trạng thái không hợp lệ"}), 400

        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        
        # Kiểm tra xem báo cáo có tồn tại và đang ở trạng thái 0 (Chờ tiếp nhận) không
        cursor.execute("SELECT report_status, tree_id, citizen_id FROM Incident_Report WHERE report_id = %s", (report_id,))
        report = cursor.fetchone()
        
        if not report:
            return jsonify({"error": "Không tìm thấy báo cáo"}), 404
            
        if int(report['report_status']) != 0:
            return jsonify({"error": "Chỉ có thể Nhận/Từ chối báo cáo đang ở trạng thái Chờ tiếp nhận"}), 400

        # Cập nhật trạng thái mới
        cursor.execute("UPDATE Incident_Report SET report_status = %s WHERE report_id = %s", (new_status, report_id))
        
        # Ghi log vào bảng History
        updated_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        reason_text = "Staff tiếp nhận báo cáo" if new_status == 1 else "Staff từ chối báo cáo"
        
        cursor.execute('''
            INSERT INTO Report_Status_History (change_time, reason, report_id, old_status, new_status, user_id) 
            VALUES (%s, %s, %s, %s, %s, %s)
        ''', (updated_at, reason_text, report_id, 0, new_status, current_user_id))
        
        sync_tree_status(conn, report['tree_id'])

        # Thông báo cho Citizen (nếu báo cáo này do Citizen gửi)
        if report.get('citizen_id'):
            if new_status == 1:
                create_notification(
                    conn, report['citizen_id'], report_id,
                    "Báo cáo đã được tiếp nhận",
                    f"Báo cáo #{report_id} (cây #{report['tree_id']}) đã được cán bộ tiếp nhận và đang chờ xử lí."
                )
            elif new_status == 3:
                create_notification(
                    conn, report['citizen_id'], report_id,
                    "Báo cáo đã bị từ chối",
                    f"Báo cáo #{report_id} (cây #{report['tree_id']}) đã bị cán bộ từ chối."
                )

        # Thông báo cho Staff vừa nhận báo cáo
        if new_status == 1:
            create_notification(
                conn, current_user_id, report_id,
                "Đã tiếp nhận báo cáo",
                f"Bạn đã tiếp nhận báo cáo #{report_id} cho cây #{report['tree_id']}."
        )

        conn.commit()
        return jsonify({"message": "Cập nhật trạng thái báo cáo thành công!"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

# API Hoàn tất xử lí báo cáo (Chuyển trạng thái 1 -> 2, dành cho Staff)
@app.route('/api/reports/<int:report_id>/complete', methods=['POST'])
@jwt_required()
def complete_report(report_id):
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        if claims.get('role') != 'Staff':
            return jsonify({"error": "Không có quyền thực hiện thao tác này"}), 403

        resolution_result = request.form.get('resolution_result', '').strip()
        if not resolution_result:
            return jsonify({"error": "Vui lòng nhập kết quả thực hiện"}), 400

        if 'image' not in request.files or request.files['image'].filename == '':
            return jsonify({"error": "Vui lòng tải lên hình ảnh minh chứng"}), 400

        file = request.files['image']
        filename = secure_filename(file.filename)
        unique_filename = f"resolved_{datetime.now().strftime('%Y%m%d%H%M%S')}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)
        resolved_image_url = f"/static/uploads/{unique_filename}"

        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        # Kiểm tra báo cáo phải đang ở trạng thái 1 (Đã tiếp nhận - Chờ xử lí)
        cursor.execute("SELECT report_status, tree_id, citizen_id FROM Incident_Report WHERE report_id = %s", (report_id,))
        report = cursor.fetchone()
        if not report:
            return jsonify({"error": "Không tìm thấy báo cáo"}), 404
        if int(report['report_status']) != 1:
            return jsonify({"error": "Chỉ có thể hoàn tất báo cáo đang ở trạng thái Đã tiếp nhận - Chờ xử lí"}), 400

        # Cập nhật trạng thái báo cáo sang 2 (Đã xử lí)
        cursor.execute("UPDATE Incident_Report SET report_status = 2 WHERE report_id = %s", (report_id,))

        # Ghi log kết quả và ảnh minh chứng vào bảng Report_Status_History
        updated_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        reason_detail = f"Hoàn tất xử lí: {resolution_result} | Ảnh: {resolved_image_url}"
        cursor.execute('''
            INSERT INTO Report_Status_History (change_time, reason, report_id, old_status, new_status, user_id)
            VALUES (%s, %s, %s, %s, %s, %s)
        ''', (updated_at, reason_detail, report_id, 1, 2, current_user_id))

        sync_tree_status(conn, report['tree_id'])

        # Thông báo cho Citizen
        if report.get('citizen_id'):
            create_notification(
                conn, report['citizen_id'], report_id,
                "Báo cáo đã được xử lí",
                f"Báo cáo #{report_id} (cây #{report['tree_id']}) đã được cán bộ hoàn tất xử lí."
            )

        # Thông báo cho Staff đã nhận/hoàn tất báo cáo
        create_notification(
            conn, current_user_id, report_id,
            "Hoàn tất xử lí báo cáo",
            f"Báo cáo #{report_id} (cây #{report['tree_id']}) đã chuyển sang trạng thái Đã xử lí."
        )

        conn.commit()
        return jsonify({"message": "Đã xác nhận hoàn tất xử lí báo cáo!"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

# API Lấy danh sách tất cả báo cáo mà Staff này đã/đang nhận
@app.route('/api/staff/my_reports', methods=['GET'])
@jwt_required()
def get_staff_my_reports():
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        if claims.get('role') != 'Staff':
            return jsonify({"error": "Không có quyền truy cập"}), 403

        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        cursor.execute('''
            SELECT DISTINCT r.report_id, r.tree_id, r.description, r.report_status as status, r.created_at
            FROM Incident_Report r
            INNER JOIN Report_Status_History h ON r.report_id = h.report_id
            WHERE h.user_id = %s AND h.new_status = 1
            ORDER BY r.created_at DESC
        ''', (current_user_id,))

        reports = cursor.fetchall()
        return jsonify(reports), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

# API Đổi mật khẩu (Dùng chung cho cả Citizen và Staff)
@app.route('/api/change-password', methods=['PUT'])
@jwt_required()
def change_password():
    try:
        current_user_id = get_jwt_identity()
        data = request.json or {}

        old_password = data.get('old_password', '')
        new_password = data.get('new_password', '')
        confirm_password = data.get('confirm_password', '')

        if not old_password or not new_password or not confirm_password:
            return jsonify({"error": "Vui lòng nhập đầy đủ các trường mật khẩu"}), 400

        if new_password != confirm_password:
            return jsonify({"error": "Mật khẩu nhập lại không khớp với mật khẩu mới"}), 400

        if new_password == old_password:
            return jsonify({"error": "Mật khẩu mới không được trùng với mật khẩu cũ"}), 400
        
        if not is_valid_password(new_password):
            return jsonify({"error": "Mật khẩu mới phải tối thiểu 6 kí tự, có ít nhất 1 chữ hoa, 1 chữ thường và 1 chữ số!"}), 400

        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        # Kiểm tra mật khẩu cũ trong Database
        cursor.execute("SELECT password_hash FROM User WHERE user_id = %s", (current_user_id,))
        user = cursor.fetchone()

        if not user:
            return jsonify({"error": "Không tìm thấy tài khoản"}), 404

        if not check_password_hash(user['password_hash'], old_password):
            return jsonify({"error": "Mật khẩu cũ không chính xác"}), 400

        # Mã hóa và cập nhật mật khẩu mới
        new_hashed_pw = generate_password_hash(new_password)
        cursor.execute("UPDATE User SET password_hash = %s WHERE user_id = %s", (new_hashed_pw, current_user_id))
        conn.commit()

        return jsonify({"message": "Đổi mật khẩu thành công!"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

# API Lấy danh sách thông báo của tài khoản đang đăng nhập
@app.route('/api/notifications', methods=['GET'])
@jwt_required()
def get_notifications():
    try:
        current_user_id = get_jwt_identity()
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT notification_id, report_id, title, message, is_read, created_at
            FROM Notification
            WHERE user_id = %s
            ORDER BY created_at DESC
        """, (current_user_id,))

        notifications = cursor.fetchall()
        return jsonify(notifications), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

# API Đánh dấu 1 thông báo đã đọc
@app.route('/api/notifications/<int:notif_id>/read', methods=['PUT'])
@jwt_required()
def mark_notification_read(notif_id):
    try:
        current_user_id = get_jwt_identity()
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE Notification SET is_read = 1
            WHERE notification_id = %s AND user_id = %s
        """, (notif_id, current_user_id))
        conn.commit()
        return jsonify({"message": "Đã đánh dấu đã đọc"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

# API Đánh dấu tất cả thông báo đã đọc
@app.route('/api/notifications/read-all', methods=['PUT'])
@jwt_required()
def mark_all_notifications_read():
    try:
        current_user_id = get_jwt_identity()
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()

        cursor.execute("UPDATE Notification SET is_read = 1 WHERE user_id = %s", (current_user_id,))
        conn.commit()
        return jsonify({"message": "Đã đánh dấu tất cả là đã đọc"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

# Phục vụ trực tiếp các file Frontend (HTML, CSS, JS) qua Flask
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

@app.route('/')
def serve_index():
    if os.path.exists(os.path.join(BASE_DIR, 'templates', 'index.html')):
        return send_from_directory(os.path.join(BASE_DIR, 'templates'), 'index.html')
    return send_from_directory(BASE_DIR, 'index.html')

@app.route('/<path:filename>')
def serve_frontend(filename):
    if os.path.exists(os.path.join(BASE_DIR, filename)):
        return send_from_directory(BASE_DIR, filename)
    if os.path.exists(os.path.join(BASE_DIR, 'templates', filename)):
        return send_from_directory(os.path.join(BASE_DIR, 'templates'), filename)
    return jsonify({"error": "Not found"}), 404

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000, debug=True, allow_unsafe_werkzeug=True)