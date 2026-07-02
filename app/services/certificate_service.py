import os
import uuid
from io import BytesIO
from datetime import datetime
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.units import inch
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.pdfgen import canvas
from app.config import settings


GOLD = HexColor("#C9A84C")
DARK_BLUE = HexColor("#1A2B4A")
LIGHT_BLUE = HexColor("#2E5090")
LIGHT_GRAY = HexColor("#F5F5F5")


def _draw_certificate(c: canvas.Canvas, width: float, height: float,
                       user_name: str, course_title: str,
                       completion_date: str, cert_number: str, score: float):
    # Background
    c.setFillColor(white)
    c.rect(0, 0, width, height, fill=1, stroke=0)

    # Outer gold border
    c.setStrokeColor(GOLD)
    c.setLineWidth(6)
    c.rect(20, 20, width - 40, height - 40, fill=0, stroke=1)

    # Inner thin border
    c.setStrokeColor(DARK_BLUE)
    c.setLineWidth(1.5)
    c.rect(32, 32, width - 64, height - 64, fill=0, stroke=1)

    # Header background strip
    c.setFillColor(DARK_BLUE)
    c.rect(20, height - 130, width - 40, 110, fill=1, stroke=0)

    # Portal name in header
    c.setFillColor(GOLD)
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(width / 2, height - 65, "EDUCATIONAL PORTAL")

    # "Certificate of Completion" title
    c.setFillColor(GOLD)
    c.setFont("Helvetica-Bold", 28)
    c.drawCentredString(width / 2, height - 100, "Certificate of Completion")

    # Decorative line under header
    c.setStrokeColor(GOLD)
    c.setLineWidth(2)
    c.line(80, height - 145, width - 80, height - 145)

    # "This is to certify that"
    c.setFillColor(DARK_BLUE)
    c.setFont("Helvetica", 14)
    c.drawCentredString(width / 2, height - 185, "This is to certify that")

    # Student name
    c.setFillColor(DARK_BLUE)
    c.setFont("Helvetica-Bold", 36)
    c.drawCentredString(width / 2, height - 235, user_name)

    # Underline below name
    name_width = c.stringWidth(user_name, "Helvetica-Bold", 36)
    c.setStrokeColor(GOLD)
    c.setLineWidth(1.5)
    c.line(width / 2 - name_width / 2, height - 242, width / 2 + name_width / 2, height - 242)

    # "has successfully completed"
    c.setFillColor(DARK_BLUE)
    c.setFont("Helvetica", 14)
    c.drawCentredString(width / 2, height - 275, "has successfully completed the course")

    # Course title
    c.setFillColor(LIGHT_BLUE)
    c.setFont("Helvetica-Bold", 22)
    c.drawCentredString(width / 2, height - 315, f'"{course_title}"')

    # Score
    c.setFillColor(DARK_BLUE)
    c.setFont("Helvetica", 12)
    c.drawCentredString(width / 2, height - 350, f"with a final score of {score:.0f}%")

    # Divider
    c.setStrokeColor(GOLD)
    c.setLineWidth(0.75)
    c.line(80, height - 370, width - 80, height - 370)

    # Date and cert number at bottom
    c.setFillColor(DARK_BLUE)
    c.setFont("Helvetica", 11)
    c.drawString(80, height - 400, f"Date Issued: {completion_date}")
    c.drawRightString(width - 80, height - 400, f"Certificate No: {cert_number}")

    # Footer signature line
    sig_x = width / 2
    c.setStrokeColor(DARK_BLUE)
    c.setLineWidth(0.75)
    c.line(sig_x - 100, 90, sig_x + 100, 90)
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(sig_x, 75, "Authorized Signature")

    # Small seal placeholder (circle)
    c.setStrokeColor(GOLD)
    c.setFillColor(LIGHT_GRAY)
    c.setLineWidth(2)
    c.circle(width - 130, 90, 40, fill=1, stroke=1)
    c.setFillColor(GOLD)
    c.setFont("Helvetica-Bold", 8)
    c.drawCentredString(width - 130, 87, "OFFICIAL")
    c.drawCentredString(width - 130, 78, "SEAL")


def generate_certificate_pdf(
    user_name: str,
    course_title: str,
    cert_number: str,
    score: float,
    output_path: str,
) -> str:
    width, height = landscape(A4)
    completion_date = datetime.utcnow().strftime("%B %d, %Y")

    c = canvas.Canvas(output_path, pagesize=landscape(A4))
    _draw_certificate(c, width, height, user_name, course_title, completion_date, cert_number, score)
    c.save()
    return output_path


def issue_certificate(user_id: int, user_name: str, course_id: int, course_title: str, score: float) -> tuple[str, str]:
    cert_number = f"CERT-{course_id:04d}-{user_id:06d}-{uuid.uuid4().hex[:6].upper()}"
    filename = f"{cert_number}.pdf"
    cert_dir = os.path.join(settings.UPLOAD_DIR, "certificates")
    os.makedirs(cert_dir, exist_ok=True)
    output_path = os.path.join(cert_dir, filename)
    generate_certificate_pdf(user_name, course_title, cert_number, score, output_path)
    file_url = f"{settings.BASE_URL}/uploads/certificates/{filename}"
    return cert_number, file_url
