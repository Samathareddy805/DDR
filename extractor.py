import os
import fitz  # PyMuPDF

def extract_pdf_data(pdf_path, output_image_dir, source_name):
    """
    Extracts text and images from a PDF.
    Saves images to output_image_dir with filename {source_name}_{page}_{index}.png.
    Returns full_text and a list of image dicts.
    """
    full_text = ""
    image_paths = []
    
    try:
        doc = fitz.open(pdf_path)
    except Exception as e:
        print(f"Error opening {pdf_path}: {e}")
        return "", []
    
    os.makedirs(output_image_dir, exist_ok=True)
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        
        # Extract text
        full_text += f"\n--- Page {page_num + 1} ---\n"
        full_text += page.get_text()
        
        # Extract images
        image_list = page.get_images(full=True)
        for img_index, img_info in enumerate(image_list):
            xref = img_info[0]
            try:
                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]
                
                image_filename = f"{source_name}_{page_num + 1}_{img_index + 1}.png"
                image_filepath = os.path.join(output_image_dir, image_filename)
                
                # Ensure it's saved as PNG
                from PIL import Image
                import io
                image = Image.open(io.BytesIO(image_bytes))
                if image.mode in ('RGBA', 'LA') or (image.mode == 'P' and 'transparency' in image.info):
                    pass
                elif image.mode != 'RGB':
                    image = image.convert('RGB')
                image.save(image_filepath, "PNG")
                
                image_paths.append({
                    "path": image_filepath,
                    "page": page_num + 1,
                    "source": source_name,
                    "filename": image_filename
                })
            except Exception as e:
                print(f"Failed to extract image {img_index} on page {page_num + 1} of {pdf_path}: {e}")
                
    doc.close()
    return full_text, image_paths
