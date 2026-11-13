import subprocess
import tempfile
import os
from faster_whisper import WhisperModel
import torch


def parse_video(file_path: str):
    """Extracts audio, transcribes with timestamps. Returns list of (text, metadata)."""
    device = "cuda" if torch.cuda.is_available() else "cpu"
    compute_type = "float16" if device == "cuda" else "int8"

    with tempfile.TemporaryDirectory() as tmp:
        audio_path = os.path.join(tmp, "audio.wav")
        try:
            subprocess.run(
                ["ffmpeg", "-y", "-i", file_path, "-vn", "-acodec", "pcm_s16le",
                 "-ar", "16000", "-ac", "1", audio_path],
                check=True, capture_output=True
            )
        except Exception as e:
            print(f"ffmpeg extraction failed for {file_path}: {e}")
            return []

        model = WhisperModel("base", device=device, compute_type=compute_type)
        segments, _ = model.transcribe(audio_path, beam_size=5)

        results = []
        for seg in segments:
            if seg.text.strip():
                results.append((seg.text.strip(), {
                    "start_time": round(seg.start, 2),
                    "end_time": round(seg.end, 2)
                }))
        return results
