from pathlib import Path

from docx import Document
from docx.shared import Pt


base = Path(__file__).resolve().parent
markdown = (base / "INFORME_TECNICO_ES4.md").read_text(encoding="utf-8")

document = Document()
document.add_heading("Informe Técnico – Viajes Aventura", 0)
document.add_paragraph(
    "TI3021 - Programación Orientada a Objeto Seguro\n"
    "Evaluación Sumativa Unidad 4\n"
    "Modalidad grupal: equipo de 3 estudiantes"
)

for line in markdown.splitlines():
    if line.startswith("# "):
        document.add_heading(line[2:], 1)
    elif line.startswith("## "):
        document.add_heading(line[3:], 2)
    elif line.startswith("### "):
        document.add_heading(line[4:], 3)
    elif line.startswith("| "):
        continue
    elif line.startswith("```"):
        continue
    elif line.startswith("- "):
        document.add_paragraph(line[2:], style="List Bullet")
    elif line.strip():
        paragraph = document.add_paragraph(line)
        paragraph.style = document.styles["Normal"]

styles = document.styles
styles["Normal"].font.name = "Calibri"
styles["Normal"].font.size = Pt(11)

output = base / "Informe_Tecnico_ES4.docx"
document.save(output)
print(output)
