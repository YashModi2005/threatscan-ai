import os
import pypdfium2 as pdfium

pdf_path = r"C:\Users\yashu\.gemini\antigravity\scratch\threatscan-ai\Documentation\Capstone_Project_II_Documentation.pdf"
pdf = pdfium.PdfDocument(pdf_path)

for i in range(len(pdf)):
    page = pdf[i]
    text = page.get_textpage().get_text_range()
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("Page ") and not l.strip().startswith("GLS UNIVERSITY")]
    heading = lines[0] if lines else "[blank / image only]"
    print(f"Page {i+1:02d}: {heading[:75]}")
