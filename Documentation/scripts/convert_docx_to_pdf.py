"""
Convert Capstone_Project_II_Documentation.docx to PDF using Microsoft Word COM.
Updates fields (including Table of Contents) before exporting.
"""

import os
import sys
import time
import win32com.client

DOC_DIR = r"C:\Users\yashu\.gemini\antigravity\scratch\threatscan-ai\Documentation"
DOCX_PATH = os.path.join(DOC_DIR, "Capstone_Project_II_Documentation.docx")
PDF_PATH = os.path.join(DOC_DIR, "Capstone_Project_II_Documentation.pdf")

def convert():
    print(f"Opening Word to convert {DOCX_PATH} -> {PDF_PATH}...")
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0

    try:
        doc = word.Documents.Open(os.path.abspath(DOCX_PATH))
        print("Document opened successfully.")

        # Update all fields in document including TOC
        print("Updating Table of Contents and fields...")
        try:
            doc.Fields.Update()
            for toc in doc.TablesOfContents:
                toc.Update()
        except Exception as e:
            print("Note on field update:", e)

        # wdFormatPDF = 17
        print("Exporting PDF...")
        doc.SaveAs(os.path.abspath(PDF_PATH), FileFormat=17)
        doc.Close(False)
        print(f"Successfully generated {PDF_PATH} ({os.path.getsize(PDF_PATH) / (1024*1024):.2f} MB)")
    finally:
        word.Quit()

if __name__ == "__main__":
    convert()
