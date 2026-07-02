import os
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.certificate import Certificate
from app.schemas.certificate import CertificateOut
from app.core.deps import get_current_user
from app.models.user import User
from app.config import settings

router = APIRouter(prefix="/certificates", tags=["certificates"])


@router.get("/me", response_model=List[CertificateOut])
def my_certificates(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(Certificate).filter(Certificate.user_id == current_user.id).all()


@router.get("/{cert_number}/download")
def download_certificate(
    cert_number: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    cert = db.query(Certificate).filter(
        Certificate.certificate_number == cert_number,
        Certificate.user_id == current_user.id,
    ).first()
    if not cert:
        raise HTTPException(status_code=404, detail="Certificate not found")

    filename = f"{cert_number}.pdf"
    path = os.path.join(settings.UPLOAD_DIR, "certificates", filename)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Certificate file not found")

    return FileResponse(
        path=path,
        media_type="application/pdf",
        filename=filename,
    )


@router.get("/verify/{cert_number}", include_in_schema=True)
def verify_certificate(cert_number: str, db: Session = Depends(get_db)):
    """Public endpoint anyone can call to verify a certificate is genuine."""
    cert = (
        db.query(Certificate)
        .filter(Certificate.certificate_number == cert_number)
        .first()
    )
    if not cert:
        raise HTTPException(status_code=404, detail="Certificate not found or invalid")
    return {
        "valid": True,
        "certificate_number": cert.certificate_number,
        "issued_at": cert.issued_at,
        "course_id": cert.course_id,
    }
