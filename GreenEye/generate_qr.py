import os
import mysql.connector
import qrcode

FRONTEND_URL = "http://192.168.1.42:8000"
OUTPUT_DIR = "static/qrcodes"
os.makedirs(OUTPUT_DIR, exist_ok=True)

conn = mysql.connector.connect(
    host='127.0.0.1',
    user='root',
    password='MatKhauMoi123!',
    database='GreenEyes'
)
cursor = conn.cursor(dictionary=True)
cursor.execute("SELECT tree_id FROM Tree")
trees = cursor.fetchall()

for tree in trees:
    tid = tree['tree_id']
    url = f"{FRONTEND_URL}/citizen_report.html?tree_id={tid}"
    img = qrcode.make(url)
    img.save(os.path.join(OUTPUT_DIR, f"tree_{tid}.png"))
    print(f"Đã tạo: {OUTPUT_DIR}/tree_{tid}.png -> {url}")

cursor.close()
conn.close()