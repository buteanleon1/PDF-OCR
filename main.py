from flask import Flask, request, jsonify
from pdf2image import convert_from_bytes
import pytesseract
import re
import tempfile

app = Flask(__name__)

def extract_text_from_pdf(pdf_bytes):
    images = convert_from_bytes(pdf_bytes)
    full_text = ""
    for img in images:
        text = pytesseract.image_to_string(img, lang="ron+eng")
        full_text += text + "\n"
    return full_text

def identify_supplier(text):
    suppliers = {
        "Auto Partner S.A.": "Auto Partner",
        "AUTONET IMPORT SRL": "Autonet",
        "INTER CARS ROMÂNIA SRL": "Inter Cars",
        "ELIT România Piese Auto": "Elit",
        "MATEROM AUTOMOTIVE SRL": "Materom",
        "AD AUTO TOTAL S.R.L.": "Auto Total",
        "Augsburg International Impex SRL": "Augsburg"
    }
    for key, name in suppliers.items():
        if key.lower() in text.lower():
            return name
    return "Necunoscut"

def parse_table(text):
    result = []
    lines = text.splitlines()
    for line in lines:
        # Cautăm linii care conțin 4 numere la final (cantitate, preț, valoare, tva)
        match = re.search(r"(.*?)\s+(\d+)\s+([\d.,]+)\s+([\d.,]+)\s+([\d.,]+)$", line.strip())
        if match:
            denumire = match.group(1).strip()
            cant = int(match.group(2))
            pret = float(match.group(3).replace(',', '.'))
            valoare = float(match.group(4).replace(',', '.'))
            tva = float(match.group(5).replace(',', '.'))
            result.append({
                "denumire": denumire,
                "cantitate": cant,
                "pret_unitar": pret,
                "valoare": valoare,
                "tva": tva
            })
    return result


@app.route("/upload-pdf", methods=["POST"])
def upload_pdf():
    if 'pdf' not in request.files:
        return jsonify({"error": "No PDF file uploaded"}), 400

    pdf_file = request.files['pdf']
    pdf_bytes = pdf_file.read()

    extracted_text = extract_text_from_pdf(pdf_bytes)
    supplier = identify_supplier(extracted_text)
    table_data = parse_table(extracted_text)

    return jsonify({
        "furnizor": supplier,
        "produse": table_data
    })

if __name__ == "__main__":
    app.run(debug=True)
