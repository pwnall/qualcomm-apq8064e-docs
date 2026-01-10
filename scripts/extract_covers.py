import os
from pdf2image import convert_from_path

TEMP_DIR = "temp"
COVERS_DIR = os.path.join(TEMP_DIR, "covers")

if not os.path.exists(COVERS_DIR):
    os.makedirs(COVERS_DIR)

files = [f for f in os.listdir(TEMP_DIR) if f.lower().endswith(".pdf")]

for filename in files:
    pdf_path = os.path.join(TEMP_DIR, filename)
    print(f"Processing {filename}...")
    try:
        images = convert_from_path(pdf_path, first_page=1, last_page=1)
        if images:
            cover_path = os.path.join(COVERS_DIR, f"{filename}.png")
            images[0].save(cover_path, "PNG")
            print(f"Saved cover to {cover_path}")
    except Exception as e:
        print(f"Error processing {filename}: {e}")
