import os
from pathlib import Path
from pypdf import PdfReader, PdfWriter

def crop_multiple_pdfs():
    # Use pathlib for more robust path handling
    folder_input = input("Enter the full path to the folder containing PDFs: ").strip().strip('"')
    folder_path = Path(folder_input)
    
    if not folder_path.is_dir():
        print(f"Error: The directory '{folder_path}' does not exist.")
        return

    # Setup output directory
    output_folder = folder_path / "cropped_files"
    output_folder.mkdir(exist_ok=True)

    # Conversion factor: 1 cm = 28.3465 points
    CM_TO_POINTS = 28.3465
    margins = {
        'left': 1.2 * CM_TO_POINTS,
        'right': 1.2 * CM_TO_POINTS,
        'top': 1.2 * CM_TO_POINTS,
        'bottom': 0.6 * CM_TO_POINTS
    }

    # Find all PDFs (case-insensitive)
    files = list(folder_path.glob("*.pdf")) + list(folder_path.glob("*.PDF"))
    # Filter out files already in the output folder to avoid recursion if run twice
    files = [f for f in files if f.parent == folder_path]

    if not files:
        print("No PDF files found in that folder.")
        return

    print(f"Found {len(files)} files. Starting process...")

    for file_path in files:
        try:
            reader = PdfReader(file_path)
            writer = PdfWriter()

            for page in reader.pages:
                # Use mediabox as the reference
                mb = page.mediabox
                
                # Calculate new coordinates based on current boundaries
                # This ensures we crop relative to the actual content area
                new_lx = float(mb.left) + margins['left']
                new_ly = float(mb.bottom) + margins['bottom']
                new_rx = float(mb.right) - margins['right']
                new_ry = float(mb.top) - margins['top']

                # Safety check: prevent negative dimensions
                if new_rx <= new_lx or new_ry <= new_ly:
                    print(f"Warning: Margins too large for a page in {file_path.name}. Skipping crop for this page.")
                else:
                    page.mediabox.lower_left = (new_lx, new_ly)
                    page.mediabox.upper_right = (new_rx, new_ry)
                    # Sync CropBox with MediaBox to ensure all viewers respect the crop
                    page.cropbox.lower_left = (new_lx, new_ly)
                    page.cropbox.upper_right = (new_rx, new_ry)

                writer.add_page(page)

            output_path = output_folder / f"{file_path.stem}_cropped.pdf"
            
            with open(output_path, "wb") as fp:
                writer.write(fp)
            
            print(f"✅ Processed: {file_path.name}")

        except Exception as e:
            print(f"❌ Failed to process {file_path.name}: {e}")

    print(f"\nDone! All files are saved in: {output_folder}")

if __name__ == "__main__":
    crop_multiple_pdfs()
