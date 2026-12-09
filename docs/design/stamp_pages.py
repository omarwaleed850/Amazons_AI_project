"""Add centred page numbers to the Arabic build guide (Chrome prints none)."""
import io
from pypdf import PdfWriter, PdfReader
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import Color

SRC = "docs/team_guide_ar.pdf"
GREY = Color(0.38, 0.38, 0.38)

writer = PdfWriter(clone_from=SRC)
total = len(writer.pages)
for i, page in enumerate(writer.pages, start=1):
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.setFont("Helvetica", 9)
    c.setFillColor(GREY)
    c.drawCentredString(A4[0] / 2.0, 26, str(i))
    c.save()
    buf.seek(0)
    page.merge_page(PdfReader(buf).pages[0])
with open(SRC, "wb") as fh:
    writer.write(fh)
print("stamped", total, "pages")
