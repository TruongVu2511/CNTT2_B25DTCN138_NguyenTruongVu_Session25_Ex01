# Phần 1. Phát hiện lỗi
#  Các lỗi chính trong code
# Kiểm tra họ tên

# python
# if full_name == "":
# Sai: chỉ kiểm tra chuỗi rỗng, không loại bỏ khoảng trắng.

# Test case 1: full_name = " "

# Kết quả hiện tại: 200 OK

# Kết quả mong đợi: 400 Bad Request

# Nguyên nhân: chưa dùng strip().

# Kiểm tra số điện thoại

# python
# if len(phone) < 10:
# Sai: chỉ kiểm tra độ dài, không kiểm tra ký tự số.

# Test case 2: phone = "09876abcde"

# Kết quả hiện tại: 200 OK

# Kết quả mong đợi: 400 Bad Request

# Nguyên nhân: không kiểm tra isdigit() và độ dài chính xác.

# Kiểm tra email

# Code hiện tại không kiểm tra email có ký tự @.

# Test case 3: email = "studentgmail.com"

# Kết quả hiện tại: 200 OK

# Kết quả mong đợi: 400 Bad Request.

# Kiểm tra file upload

# Không kiểm tra định dạng file.

# Test case 4: avatar = student-profile.pdf

# Kết quả hiện tại: 200 OK

# Kết quả mong đợi: 400 Bad Request.

# Kiểm tra kích thước file

# Không kiểm tra dung lượng.

# Test case 5: upload ảnh > 2 MB.

# Kết quả hiện tại: 200 OK

# Kết quả mong đợi: 413 Payload Too Large.

# Tên file bị ghi đè

# python
# file_path = UPLOAD_DIR / avatar.filename
# Sai: dùng trực tiếp tên file người dùng gửi lên.

# Test case 6: hai sinh viên cùng upload avatar.jpg.

# Kết quả hiện tại: file cũ bị ghi đè.

# Kết quả mong đợi: sinh tên file mới, không ghi đè.

from pathlib import Path
from fastapi import FastAPI, File, Form, UploadFile, HTTPException, status
import uuid

app = FastAPI()
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_COURSES = [
    "Python Basic",
    "FastAPI",
    "Data Analysis",
]

ALLOWED_EXTENSIONS = ["jpg", "jpeg", "png"]
MAX_FILE_SIZE = 2 * 1024 * 1024  # 2 MB


@app.post("/students/register")
async def register_student(
    full_name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    course: str = Form(...),
    avatar: UploadFile = File(...),
):
    if full_name.strip() == "":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Full name is required",
        )

    if "@" not in email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid email",
        )

    if not phone.isdigit() or len(phone) != 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid phone number",
        )

    if course not in ALLOWED_COURSES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Course is not available",
        )

    ext = avatar.filename.split(".")[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Avatar must be JPG or PNG",
        )

    content = await avatar.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File too large",
        )

    new_filename = f"{uuid.uuid4().hex}.{ext}"
    file_path = UPLOAD_DIR / new_filename

    with open(file_path, "wb") as file:
        file.write(content)

    return {
        "success": True,
        "message": "Registration successful",
        "data": {
            "full_name": full_name.strip(),
            "email": email,
            "phone": phone,
            "course": course,
            "avatar": str(file_path),
        },
    }