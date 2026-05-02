import fitz
import os
from PIL import Image

os.makedirs("inputs", exist_ok=True)

# Create a dummy image (a simple red square PNG)
img = Image.new('RGB', (100, 100), color = 'red')
img.save('dummy.png')

# 1. Inspection Report
doc1 = fitz.open()
page1 = doc1.new_page()
page1.insert_text((50, 50), "Inspection Report\n\nNorth Wall has cracks and staining.")
# insert image
page1.insert_image(fitz.Rect(50, 100, 150, 200), filename="dummy.png")
doc1.save("inputs/inspection_report.pdf")
doc1.close()

# 2. Thermal Report
doc2 = fitz.open()
page2 = doc2.new_page()
page2.insert_text((50, 50), "Thermal Report\n\nRoof shows thermal anomalies (cooling) indicating water leak.")
page2.insert_image(fitz.Rect(50, 100, 150, 200), filename="dummy.png")
doc2.save("inputs/thermal_report.pdf")
doc2.close()

os.remove('dummy.png')
print("Mock PDFs created in inputs/")
