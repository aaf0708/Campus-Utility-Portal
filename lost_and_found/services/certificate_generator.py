"""
Certificate Generator Service
Generates PDF certificates with QR codes for campus events.
"""

import os
import io
import qrcode

from PIL import Image as PILImage, ImageDraw, ImageFont

from django.conf import settings
from django.core.files.base import ContentFile

from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib import colors
from reportlab.lib.units import mm, inch
from reportlab.platypus import SimpleDocTemplate, Spacer
from reportlab.pdfgen import canvas


# ---------------------------------------------------------------------------
# Asset paths
# ---------------------------------------------------------------------------
ASSETS_DIR = os.path.join(settings.BASE_DIR, "lost_and_found", "static", "certificates")
LOGO_PATH = os.path.join(ASSETS_DIR, "logo.png")
SIGNATURE_PATH = os.path.join(ASSETS_DIR, "signature.png")


def _ensure_assets():
    """Create static asset images (logo + signature) if they don't exist yet."""
    os.makedirs(ASSETS_DIR, exist_ok=True)

    # ---- Logo ----
    if not os.path.exists(LOGO_PATH):
        w, h = 320, 100
        img = PILImage.new("RGBA", (w, h), (255, 255, 255, 0))
        draw = ImageDraw.Draw(img)
        # Outer circle icon
        draw.ellipse([8, 10, 84, 86], fill=(30, 64, 175), outline=(255, 255, 255), width=3)
        # "C" letter in circle
        try:
            fnt_big = ImageFont.truetype("arialbd.ttf", 46)
        except Exception:
            fnt_big = ImageFont.load_default()
        draw.text((28, 20), "C", fill=(255, 255, 255), font=fnt_big)
        # Text
        try:
            fnt_title = ImageFont.truetype("arialbd.ttf", 22)
            fnt_sub = ImageFont.truetype("arial.ttf", 12)
        except Exception:
            fnt_title = ImageFont.load_default()
            fnt_sub = ImageFont.load_default()
        draw.text((96, 22), "Campus Connect", fill=(30, 64, 175), font=fnt_title)
        draw.text((97, 54), "Campus Utility Portal", fill=(100, 116, 139), font=fnt_sub)
        img.save(LOGO_PATH)

    # ---- Signature ----
    if not os.path.exists(SIGNATURE_PATH):
        w, h = 260, 80
        img = PILImage.new("RGBA", (w, h), (255, 255, 255, 0))
        draw = ImageDraw.Draw(img)
        try:
            fnt = ImageFont.truetype("times.ttf", 36)
        except Exception:
            try:
                fnt = ImageFont.truetype("arial.ttf", 32)
            except Exception:
                fnt = ImageFont.load_default()
        draw.text((10, 8), "Dr. A. Sharma", fill=(30, 30, 90), font=fnt)
        # Underline
        draw.line([(10, 62), (250, 62)], fill=(30, 30, 90), width=2)
        img.save(SIGNATURE_PATH)


# ---------------------------------------------------------------------------
# QR Code Generation
# ---------------------------------------------------------------------------
def generate_qr_code(cert_id: str, base_url: str = "http://localhost:5173") -> ContentFile:
    """
    Generates a QR code image pointing to the verification page.
    Returns a Django ContentFile suitable for saving to an ImageField.
    """
    verify_url = f"{base_url}/verify?id={cert_id}"
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=6,
        border=2,
    )
    qr.add_data(verify_url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="#1e3a8a", back_color="white").convert("RGB")

    buf = io.BytesIO()
    qr_img.save(buf, format="PNG")
    buf.seek(0)
    return ContentFile(buf.read(), name=f"{cert_id}_qr.png")


# ---------------------------------------------------------------------------
# PDF Generation
# ---------------------------------------------------------------------------
def generate_certificate_pdf(certificate, authority_name=None, authority_signature=None) -> ContentFile:
    """
    Generates a landscape A4 PDF certificate.
    Returns a Django ContentFile suitable for saving to a FileField.
    """
    _ensure_assets()
    
    # Use provided info or fallback to model fields or defaults
    issuer_name = authority_name or certificate.authority_name or certificate.organizer_name or "Campus Connect"
    
    page_w, page_h = landscape(A4)   # 841 x 595 pts
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=landscape(A4))

    # ---- Background gradient fill (light cream) ----
    c.setFillColor(colors.HexColor("#FDFAF5"))
    c.rect(0, 0, page_w, page_h, fill=1, stroke=0)

    # ---- Outer decorative border (double) ----
    margin = 18
    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.setLineWidth(3)
    c.rect(margin, margin, page_w - 2 * margin, page_h - 2 * margin, fill=0)
    c.setLineWidth(1)
    c.rect(margin + 6, margin + 6, page_w - 2 * (margin + 6), page_h - 2 * (margin + 6), fill=0)

    # ---- Corner ornament dots ----
    dot_r = 5
    c.setFillColor(colors.HexColor("#1e3a8a"))
    for cx, cy in [
        (margin, margin), (page_w - margin, margin),
        (margin, page_h - margin), (page_w - margin, page_h - margin),
    ]:
        c.circle(cx, cy, dot_r, fill=1, stroke=0)

    # ---- Logo (top-left) ----
    logo_w, logo_h = 140, 44
    if os.path.exists(LOGO_PATH):
        c.drawImage(
            LOGO_PATH,
            margin + 18, page_h - margin - 18 - logo_h,
            width=logo_w, height=logo_h,
            preserveAspectRatio=True, mask="auto"
        )

    # ---- Header accent line ----
    accent_y = page_h - margin - 18 - logo_h - 14
    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.setLineWidth(1.5)
    c.line(margin + 18, accent_y, page_w - margin - 18, accent_y)

    # ---- "CERTIFICATE OF PARTICIPATION" title ----
    c.setFont("Times-Bold", 32)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    title_text = "CERTIFICATE OF PARTICIPATION"
    c.drawCentredString(page_w / 2, accent_y - 54, title_text)

    # ---- Sub-header divider ----
    c.setStrokeColor(colors.HexColor("#bfdbfe"))
    c.setLineWidth(1)
    divider_y = accent_y - 68
    c.line(page_w / 2 - 160, divider_y, page_w / 2 + 160, divider_y)

    # ---- "This is to certify that" ----
    c.setFont("Times-Italic", 15)
    c.setFillColor(colors.HexColor("#475569"))
    c.drawCentredString(page_w / 2, divider_y - 36, "This is to certify that")

    # ---- Recipient Name ----
    user_name = (
        certificate.user.get_full_name()
        or certificate.user.full_name
        or certificate.user.username
    )
    c.setFont("Times-BoldItalic", 38)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.drawCentredString(page_w / 2, divider_y - 82, user_name)

    # Name underline
    name_width = c.stringWidth(user_name, "Times-BoldItalic", 38)
    c.setStrokeColor(colors.HexColor("#93c5fd"))
    c.setLineWidth(1.2)
    c.line(
        page_w / 2 - name_width / 2, divider_y - 90,
        page_w / 2 + name_width / 2, divider_y - 90,
    )

    # ---- Body text ----
    c.setFont("Times-Roman", 14)
    c.setFillColor(colors.HexColor("#334155"))
    body_y = divider_y - 118
    c.drawCentredString(
        page_w / 2, body_y,
        "has successfully participated in"
    )

    # ---- Event name ----
    c.setFont("Times-Bold", 20)
    c.setFillColor(colors.HexColor("#0f172a"))
    event_y = body_y - 32
    c.drawCentredString(page_w / 2, event_y, f'"{certificate.event.title}"')

    # ---- Date & Location ----
    event_date = certificate.event.date.strftime("%B %d, %Y")
    c.setFont("Times-Roman", 13)
    c.setFillColor(colors.HexColor("#64748b"))
    c.drawCentredString(
        page_w / 2, event_y - 26,
        f"held on {event_date}  |  {certificate.event.location}"
    )

    # ---- Bottom row: Cert ID  |  Signature  |  QR Code ----
    bottom_base = margin + 38

    # -- Certificate ID (left) --
    c.setFont("Helvetica", 8)
    c.setFillColor(colors.HexColor("#94a3b8"))
    c.drawString(margin + 22, bottom_base + 28, "CERTIFICATE ID")
    c.setFont("Courier-Bold", 11)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.drawString(margin + 22, bottom_base + 12, certificate.certificate_id)

    # -- Signature (centre) --
    sig_center_x = page_w / 2
    sig_w, sig_h = 140, 44
    
    # Try to use authority signature if provided, otherwise default
    sig_to_draw = None
    if authority_signature:
        sig_to_draw = authority_signature
    elif certificate.authority_signature:
        sig_to_draw = certificate.authority_signature.path
    elif os.path.exists(SIGNATURE_PATH):
        sig_to_draw = SIGNATURE_PATH

    if sig_to_draw:
        c.drawImage(
            sig_to_draw,
            sig_center_x - sig_w / 2, bottom_base + 10,
            width=sig_w, height=sig_h,
            preserveAspectRatio=True, mask="auto"
        )
    c.setFont("Helvetica", 9)
    c.setFillColor(colors.HexColor("#475569"))
    c.drawCentredString(sig_center_x, bottom_base - 2, issuer_name)

    # -- QR code (right) --
    qr_size = 68
    qr_x = page_w - margin - 22 - qr_size
    qr_y = bottom_base + 2
    if certificate.qr_code and certificate.qr_code.name:
        qr_path = os.path.join(settings.MEDIA_ROOT, certificate.qr_code.name)
        if os.path.exists(qr_path):
            c.drawImage(qr_path, qr_x, qr_y, width=qr_size, height=qr_size)
    c.setFont("Helvetica", 7)
    c.setFillColor(colors.HexColor("#94a3b8"))
    c.drawCentredString(qr_x + qr_size / 2, qr_y - 9, "Scan to verify")

    # ---- Finalize ----
    c.save()
    buf.seek(0)
    return ContentFile(buf.read(), name=f"{certificate.certificate_id}.pdf")


# ---------------------------------------------------------------------------
# Bulk generation for an event
# ---------------------------------------------------------------------------
def generate_for_event(event, organizer_name: str = "Campus Connect", authority_name: str = None, authority_signature_file = None, base_url: str = "http://localhost:5173") -> dict:
    """
    Generates certificates for all RSVP'd attendees of an event.
    Skips attendees who already have a certificate for this event.

    Returns: {"created": int, "skipped": int, "errors": list}
    """
    from lost_and_found.models import Certificate  # avoid circular import

    attendees = event.attendees.all()
    created = 0
    skipped = 0
    errors = []

    for user in attendees:
        # Skip if already issued
        if Certificate.objects.filter(user=user, event=event).exists():
            skipped += 1
            continue

        try:
            cert = Certificate(
                user=user,
                event=event,
                organizer_name=organizer_name or "Campus Connect",
                authority_name=authority_name,
            )
            if authority_signature_file:
                cert.authority_signature = authority_signature_file
            cert.save()  # triggers certificate_id generation

            # Generate QR code first (PDF embeds it)
            qr_file = generate_qr_code(cert.certificate_id, base_url=base_url)
            cert.qr_code.save(f"{cert.certificate_id}_qr.png", qr_file, save=True)

            # Generate PDF
            pdf_file = generate_certificate_pdf(cert, authority_name=authority_name)
            cert.pdf_file.save(f"{cert.certificate_id}.pdf", pdf_file, save=True)

            created += 1

        except Exception as e:
            errors.append({"user": user.username, "error": str(e)})

    return {"created": created, "skipped": skipped, "errors": errors}


def generate_for_users(event, user_identifiers: list, organizer_name: str = "Campus Connect", authority_name: str = None, authority_signature_file = None, base_url: str = "http://localhost:5173") -> dict:
    """
    Generates certificates for a specific list of users (by username or email).
    Does NOT require users to be RSVP'd to the event.
    Skips identifiers that don't match any user.

    Returns: {"created": int, "skipped": int, "not_found": list, "errors": list}
    """
    from lost_and_found.models import Certificate
    from accounts.models import CustomUser
    from django.db.models import Q

    created = 0
    skipped = 0
    not_found = []
    errors = []

    for identifier in user_identifiers:
        if not identifier or not str(identifier).strip():
            continue
        
        ident = str(identifier).strip()
        
        try:
            # Find user by username or email
            user = CustomUser.objects.filter(Q(username=ident) | Q(email=ident)).first()
            
            if not user:
                not_found.append(ident)
                continue

            # Skip if already issued
            if Certificate.objects.filter(user=user, event=event).exists():
                skipped += 1
                continue

            cert = Certificate(
                user=user,
                event=event,
                organizer_name=organizer_name or "Campus Connect",
                authority_name=authority_name,
            )
            if authority_signature_file:
                cert.authority_signature = authority_signature_file
            cert.save()

            # Generate QR code
            qr_file = generate_qr_code(cert.certificate_id, base_url=base_url)
            cert.qr_code.save(f"{cert.certificate_id}_qr.png", qr_file, save=True)

            # Generate PDF
            pdf_file = generate_certificate_pdf(cert, authority_name=authority_name)
            cert.pdf_file.save(f"{cert.certificate_id}.pdf", pdf_file, save=True)

            created += 1

        except Exception as e:
            errors.append({"identifier": ident, "error": str(e)})

    return {
        "created": created,
        "skipped": skipped,
        "not_found": not_found,
        "errors": errors
    }

