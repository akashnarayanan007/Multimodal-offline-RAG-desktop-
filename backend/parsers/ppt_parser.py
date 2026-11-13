from pptx import Presentation


def parse_pptx(file_path: str):
    """Returns list of (text, metadata) per slide for evidence replay."""
    prs = Presentation(file_path)
    slides_data = []
    for i, slide in enumerate(prs.slides, start=1):
        texts = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                texts.append(shape.text_frame.text)
        notes = ""
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
            notes = slide.notes_slide.notes_text_frame.text
        content = "\n".join(texts)
        if notes:
            content += f"\n[Speaker Notes]: {notes}"
        if content.strip():
            slides_data.append((content, {"slide_number": i}))
    return slides_data
