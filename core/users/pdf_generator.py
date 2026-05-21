from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

def create_resume_pdf(output_path: str, *, name: str, location: str, email: str, phone: str, portfolio_text: str) -> None:
    c = canvas.Canvas(output_path, pagesize=A4)
    width, height = A4

    y = height - 60
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y, name)
    y -= 25

    c.setFont("Helvetica", 10)
    c.drawString(50, y, f"Location: {location} | Email: {email or 'Not provided'} | Phone: {phone or 'Not provided'}")
    y -= 30

    c.setFont("Helvetica", 10)
    lines = (portfolio_text or "").splitlines()
    if not lines:
        lines = ["No portfolio content available."]

    for line in lines:
        if y < 60:
            c.showPage()
            y = height - 60
            c.setFont("Helvetica", 10)
        c.drawString(50, y, line[:110])
        y -= 14

    c.save()