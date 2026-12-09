import os
from dotenv import load_dotenv
import cloudinary
import cloudinary.uploader
from fastapi import HTTPException, UploadFile, status

load_dotenv()

cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET"),
    secure=True,
)


async def upload_media(file: UploadFile, folder: str = "voluntariado") -> dict:
    try:
        result = cloudinary.uploader.upload(
            file.file,
            folder=folder,
            resource_type="auto",
        )
        return {
            "public_id": result["public_id"],
            "url": result["secure_url"],
        }
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al subir archivo a Cloudinary: {exc}",
        )
    finally:
        await file.close()