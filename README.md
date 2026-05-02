# DDR Pipeline

This system automates the creation of a Detailed Diagnostic Report (DDR) by analyzing an Inspection Report and a Thermal Report. It extracts text and embedded images from the PDFs, uses an LLM (Anthropic Claude) to intelligently merge and reason over the data, and renders a professionally formatted HTML and PDF report.

## Setup Instructions
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Set up environment variables:
   Create a `.env` file in the root directory and add your Anthropic API key:
   ```env
   ANTHROPIC_API_KEY=your_key_here
   ```

## How to Use
1. Place your input PDFs in the `inputs/` directory:
   - `inputs/inspection_report.pdf`
   - `inputs/thermal_report.pdf`
2. Run the main pipeline script:
   ```bash
   python main.py
   ```
3. The generated reports will be available at:
   - `outputs/ddr_report.html`
   - `outputs/ddr_report.pdf`
   Extracted texts and images are available in `outputs/extracted/`.

## Limitations
- Extraction depends on the PDF having a proper text layer (scanned images without OCR will yield no text).
- Image matching by the LLM is heuristic-based (relying on page context, names, and proximity).
