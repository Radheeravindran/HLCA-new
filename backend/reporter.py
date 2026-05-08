from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib import colors
import base64
import io
import os
import time

REPORT_DIR = 'reports'
ASSETS_DIR = 'assets'

# Ensure directories exist
if not os.path.exists(REPORT_DIR):
    os.makedirs(REPORT_DIR)

def generate_report(incident_data):
    """
    HLCA v1.0 Enterprise Report Generator.
    Generates a legal-ready digital forensic report.
    """
    timestamp_val = incident_data.get('timestamp', time.time())
    # Format timestamp for filename
    time_struct = time.localtime(timestamp_val)
    timestamp_str = time.strftime("%Y%m%d-%H%M%S", time_struct)
    
    report_filename = f"HLCA_Report_{timestamp_str}.pdf"
    report_path = os.path.join(REPORT_DIR, report_filename)
    
    c = canvas.Canvas(report_path, pagesize=letter)
    width, height = letter
    
    # --- 1. Header Section ---
    # Draw Background Header Rectangle
    c.setFillColor(colors.HexColor("#001F3F")) # Deep Navy
    c.rect(0, height - 100, width, 100, fill=1)
    
    # Add Logo
    logo_path = os.path.join(ASSETS_DIR, 'logo.png')
    if os.path.exists(logo_path):
        try:
            c.drawImage(logo_path, 30, height - 85, width=70, height=70, preserveAspectRatio=True, mask='auto')
        except:
            pass
    
    # Title
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 24)
    c.drawString(120, height - 60, "Digital Forensic Evidence Report")
    
    c.setFont("Helvetica", 10)
    c.drawString(120, height - 80, "HLCA - Hybrid Lexicon CyberBERT Adversarial Agent")
    c.drawRightString(width - 30, height - 30, f"ID: {str(incident_data.get('evidence_hash', 'N/A'))[:12].upper()}")
    
    # --- 2. Incident Summary ---
    y = height - 140
    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y, "1. Incident Summary")
    c.line(50, y - 5, width - 50, y - 5)
    y -= 30
    
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, y, "Timestamp:")
    c.setFont("Helvetica", 10)
    c.drawString(150, y, time.ctime(timestamp_val))
    y -= 15
    
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, y, "Platform/URL:")
    c.setFont("Helvetica", 10)
    c.drawString(150, y, incident_data.get('url', 'Unknown'))
    y -= 15
    
    analysis = incident_data.get('analysis', {})
    severity = str(analysis.get('label', 'Safe')).upper()
    
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, y, "Severity Level:")
    
    # Color coding for severity
    if severity in ['CRITICAL', 'HIGH']:
        c.setFillColor(colors.red)
    elif severity == 'MODERATE':
        c.setFillColor(colors.orange)
    else:
        c.setFillColor(colors.green)
        
    c.drawString(150, y, severity)
    c.setFillColor(colors.black)
    y -= 30
    
    # --- 3. Evidence Content ---
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, "2. Captured Content")
    y -= 20
    
    c.setFont("Helvetica-Oblique", 10)
    content_text = incident_data.get('text', '')
    
    text_obj = c.beginText(50, y)
    text_obj.setFont("Helvetica", 10)
    # Simple word wrap
    words = content_text.split()
    line = ""
    for word in words:
        if len(line + word) < 90:
            line += word + " "
        else:
            text_obj.textLine(line)
            line = word + " "
            y -= 12
    text_obj.textLine(line)
    c.drawText(text_obj)
    y -= 40
    
    # --- 4. Forensic Evidence (Screenshot) ---
    if y < 350:
        c.showPage()
        y = height - 50
        
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, "3. Visual Evidence Gallery")
    y -= 20
    
    screenshot_b64 = incident_data.get('screenshot_data')
    if screenshot_b64:
        try:
            if ',' in screenshot_b64:
                screenshot_b64 = screenshot_b64.split(',')[1]
            img_data = base64.b64decode(screenshot_b64)
            img = ImageReader(io.BytesIO(img_data))
            c.drawImage(img, 50, y - 300, width=500, height=300, preserveAspectRatio=True)
            y -= 310
            c.setFont("Helvetica-Oblique", 8)
            c.drawString(50, y, "Figure 1: Automated tamper-proof screenshot capture upon threshold breach.")
            y -= 30
        except:
            c.drawString(50, y, "[Error: Screenshot corrupted or missing]")
            y -= 20

    # --- 5. Evidence Integrity Section ---
    if y < 150:
        c.showPage()
        y = height - 50

    c.setFillColor(colors.HexColor("#F0F0F0"))
    c.rect(50, y - 80, width - 100, 80, fill=1, stroke=0)
    c.setFillColor(colors.black)
    
    c.setFont("Helvetica-Bold", 10)
    c.drawString(60, y - 20, "4. Integrity Declaration & Chain of Custody")
    c.setFont("Helvetica", 8)
    c.drawString(60, y - 40, f"Composite HLCA SHA-256 Hash: {incident_data.get('hlca_evidence_hash', 'N/A')}")
    c.drawString(60, y - 55, f"Digital Signature (Chain of Custody): {incident_data.get('evidence_hash', 'N/A')}")
    c.drawString(60, y - 70, "Verification Statement: This evidence was captured automatically and hashed instantly to prevent tampering.")
    y -= 110
    
    # --- 6. Legal References ---
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, y, "5. Relevant Legal Provisions (Indicative)")
    y -= 15
    c.setFont("Helvetica", 8)
    legal_text = [
        "- Information Technology Act, Sec 66A/67: Punishment for sending offensive messages.",
        "- IPC Section 354D: Stalking / Online Harassment.",
        "- IPC Section 509: Word, gesture or act intended to insult the modesty of a woman.",
        "- International Standards: Budapest Convention on Cybercrime Articles 16-18 (Evidence Preservation)."
    ]
    for line in legal_text:
        c.drawString(60, y, line)
        y -= 12
        
    # Footer
    c.setFont("Helvetica", 8)
    c.drawCentredString(width/2, 30, f"HLCA Forensic Report - Proprietary & Confidential")
    
    c.save()
    return report_filename
