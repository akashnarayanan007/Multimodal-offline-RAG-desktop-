import torch
from faster_whisper import WhisperModel

def parse_audio(file_path: str) -> str:
    """Transcribes an audio file using faster-whisper with dynamic device mapping."""
    device = "cuda" if torch.cuda.is_available() else "cpu"
    # Use float16 on GPU for performance, int8 on CPU to avoid fallback errors
    compute_type = "float16" if device == "cuda" else "int8"
    
    print(f"Transcribing {file_path} on {device}...")
    try:
        model = WhisperModel("base", device=device, compute_type=compute_type)
        segments, info = model.transcribe(file_path, beam_size=5)
        text = " ".join(segment.text for segment in segments)
        return text.strip()
    except Exception as e:
        print(f"Error parsing audio {file_path}: {e}")
        return ""
