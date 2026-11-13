import torch
from faster_whisper import WhisperModel

def parse_audio(file_path: str):
    """Transcribes an audio file using faster-whisper with dynamic device mapping.
    Returns list of (text, metadata) with timestamps for evidence replay."""
    device = "cuda" if torch.cuda.is_available() else "cpu"
    compute_type = "float16" if device == "cuda" else "int8"
    model = WhisperModel("base", device=device, compute_type=compute_type)
    segments, _ = model.transcribe(file_path, beam_size=5)
    results = []
    for seg in segments:
        if seg.text.strip():
            results.append((seg.text.strip(), {"start_time": round(seg.start, 2), "end_time": round(seg.end, 2)}))
    return results
