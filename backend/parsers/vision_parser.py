import base64
import requests
import sys
import os

# Ensure config can be imported from parent
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def parse_image(file_path: str) -> str:
    """Uses Ollama's local vision API to describe an image."""
    print(f"Describing image {file_path} using {config.OLLAMA_VISION_MODEL}...")
    try:
        with open(file_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
        
        payload = {
            "model": config.OLLAMA_VISION_MODEL,
            "prompt": "Describe this image in detail, including any visible text, names, numbers, and labels.",
            "images": [encoded_string],
            "stream": False
        }
        
        response = requests.post(f"{config.OLLAMA_BASE_URL}/api/generate", json=payload)
        response.raise_for_status()
        result = response.json()
        return result.get("response", "")
    except Exception as e:
        print(f"Error parsing image {file_path}: {e}")
        return ""
