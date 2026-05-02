import os
import sys
from dotenv import load_dotenv
from extractor import extract_pdf_data
from llm_processor import generate_ddr_json
from report_builder import build_report

def main():
    # Load environment variables
    load_dotenv()
    
    # Define paths
    base_dir = os.path.dirname(os.path.abspath(__file__))
    inputs_dir = os.path.join(base_dir, "inputs")
    outputs_dir = os.path.join(base_dir, "outputs")
    extracted_dir = os.path.join(outputs_dir, "extracted")
    images_dir = os.path.join(extracted_dir, "images")
    templates_dir = os.path.join(base_dir, "templates")
    
    inspection_pdf = os.path.join(inputs_dir, "inspection_report.pdf")
    thermal_pdf = os.path.join(inputs_dir, "thermal_report.pdf")
    
    inspection_text_out = os.path.join(extracted_dir, "inspection_text.txt")
    thermal_text_out = os.path.join(extracted_dir, "thermal_text.txt")
    
    output_html = os.path.join(outputs_dir, "ddr_report.html")
    output_pdf = os.path.join(outputs_dir, "ddr_report.pdf")
    
    # 1. Check inputs
    if not os.path.exists(inspection_pdf) or not os.path.exists(thermal_pdf):
        print("Error: inputs/inspection_report.pdf and/or inputs/thermal_report.pdf not found.")
        print("Please place the required PDF files in the inputs directory.")
        sys.exit(1)
        
    os.makedirs(outputs_dir, exist_ok=True)
    os.makedirs(extracted_dir, exist_ok=True)
    os.makedirs(images_dir, exist_ok=True)
    
    # 2. Extract Data
    print("Extracting data from Inspection Report...")
    ins_text, ins_images = extract_pdf_data(inspection_pdf, images_dir, "inspection")
    if not ins_text.strip():
        print("Warning: No text extracted from Inspection Report. It might be a scanned PDF without a text layer.")
        
    print("Extracting data from Thermal Report...")
    th_text, th_images = extract_pdf_data(thermal_pdf, images_dir, "thermal")
    if not th_text.strip():
        print("Warning: No text extracted from Thermal Report. It might be a scanned PDF without a text layer.")
        
    all_images = ins_images + th_images
    if not all_images:
        print("Notice: No images extracted from either report.")
    
    # 3. Save extracted text
    with open(inspection_text_out, "w", encoding="utf-8") as f:
        f.write(ins_text)
    with open(thermal_text_out, "w", encoding="utf-8") as f:
        f.write(th_text)
        
    # 4. LLM Processing
    print("Calling LLM to generate DDR structure...")
    try:
        ddr_json = generate_ddr_json(ins_text, th_text, all_images)
    except Exception as e:
        print(f"Error during LLM processing: {e}")
        sys.exit(1)
        
    # 5. Build Report
    print("Building final HTML and PDF report...")
    build_report(ddr_json, all_images, templates_dir, output_html, output_pdf)

if __name__ == "__main__":
    main()
