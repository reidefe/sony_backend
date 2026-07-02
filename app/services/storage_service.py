import os
import uuid
import aiofiles
from fastapi import UploadFile, HTTPException
from app.config import settings

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}
ALLOWED_VIDEO_TYPES = {"video/mp4", "video/webm", "video/ogg"}
ALLOWED_DOC_TYPES = {"application/pdf"}
MAX_IMAGE_SIZE = 5 * 1024 * 1024   # 5 MB
MAX_VIDEO_SIZE = 500 * 1024 * 1024  # 500 MB
MAX_DOC_SIZE = 50 * 1024 * 1024     # 50 MB


async def save_upload(file: UploadFile, subfolder: str, allowed_types: set, max_size: int) -> str:
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail=f"File type '{file.content_type}' not allowed")

    content = await file.read()
    if len(content) > max_size:
        raise HTTPException(status_code=413, detail="File too large")

    ext = os.path.splitext(file.filename or "")[1].lower() or ".bin"
    filename = f"{uuid.uuid4().hex}{ext}"
    dest_dir = os.path.join(settings.UPLOAD_DIR, subfolder)
    os.makedirs(dest_dir, exist_ok=True)
    dest_path = os.path.join(dest_dir, filename)

    async with aiofiles.open(dest_path, "wb") as f:
        await f.write(content)

    return f"{settings.BASE_URL}/uploads/{subfolder}/{filename}"


async def save_thumbnail(file: UploadFile) -> str:
    return await save_upload(file, "thumbnails", ALLOWED_IMAGE_TYPES, MAX_IMAGE_SIZE)


async def save_lesson_video(file: UploadFile) -> str:
    return await save_upload(file, "lessons", ALLOWED_VIDEO_TYPES | ALLOWED_DOC_TYPES, MAX_VIDEO_SIZE)


async def save_lesson_file(file: UploadFile) -> str:
    return await save_upload(file, "lessons", ALLOWED_DOC_TYPES | ALLOWED_IMAGE_TYPES, MAX_DOC_SIZE)


def delete_file(file_url: str):
    if not file_url or not file_url.startswith(settings.BASE_URL):
        return
    relative = file_url[len(settings.BASE_URL) + 1:]  # strip leading slash
    path = os.path.join(settings.UPLOAD_DIR, relative.replace("uploads/", "", 1))
    if os.path.exists(path):
        os.remove(path)
