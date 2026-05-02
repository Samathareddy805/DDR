import os
import json
from groq import Groq

def generate_ddr_json(inspection_text, thermal_text, image_paths):
    """
    Calls Groq API to merge and deduplicate text and assign images.
    Returns a parsed JSON object.
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key or api_key == "your_groq_api_key_here":
        raise ValueError("GROQ_API_KEY environment variable is not set or is a placeholder. Please add your key to the .env file.")
    
    client = Groq(api_key=api_key)
    
    image_list_str = json.dumps([img["filename"] for img in image_paths])
    
    system_instruction = f"""
You are an expert building diagnostics engineer. You have been given two documents:
1. An Inspection Report with site observations
2. A Thermal Report with temperature readings and thermal findings

Also available are image filenames extracted from these documents: {image_list_str}

Your job:
- Carefully read both documents
- Merge and deduplicate findings logically
- Do NOT invent any facts not present in the documents
- If information is missing, write exactly "Not Available"
- If information conflicts between documents, explicitly state the conflict
- Match each area observation to relevant image filenames from the provided list (by inferring from context — area names, page proximity, thermal labels)
- Use simple, professional, client-friendly language

Return ONLY a valid JSON object with no markdown formatting, no preamble, no explanation. The JSON must follow this schema exactly:
{{
  "property_issue_summary": "...",
  "area_wise_observations": [
    {{
      "area": "...",
      "observation": "...",
      "relevant_images": ["filename1.png", "filename2.png"]
    }}
  ],
  "probable_root_cause": "...",
  "severity_assessment": {{
    "level": "Low | Medium | High | Critical",
    "reasoning": "..."
  }},
  "recommended_actions": ["...", "..."],
  "additional_notes": "...",
  "missing_or_unclear_info": "..."
}}
"""

    user_prompt = f"""
--- INSPECTION REPORT TEXT ---
{inspection_text}

--- THERMAL REPORT TEXT ---
{thermal_text}
"""

    # Using llama-3.3-70b-versatile for high quality logical reasoning and JSON mode
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.2,
            response_format={"type": "json_object"}
        )
        
        response_text = response.choices[0].message.content.strip()
        return json.loads(response_text)
        
    except json.JSONDecodeError:
        print("Failed to parse JSON. Retrying once...")
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": user_prompt + "\nIMPORTANT: You must return ONLY valid JSON. Nothing else."}
            ],
            temperature=0.2,
            response_format={"type": "json_object"}
        )
        
        response_text = response.choices[0].message.content.strip()
        return json.loads(response_text)
