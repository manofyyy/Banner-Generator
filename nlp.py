import os
import sys


def _load_hf_pipeline():
    """Import HuggingFace pipeline without being shadowed by local transformers.py."""
    local_dir = os.path.dirname(os.path.abspath(__file__))
    original_sys_path = list(sys.path)
    try:
        sys.path = [p for p in sys.path if os.path.abspath(p or '.') != local_dir]
        sys.modules.pop('transformers', None)
        from transformers import pipeline
        return pipeline
    finally:
        sys.path = original_sys_path


def generate_text(prompt):
    try:
        pipeline = _load_hf_pipeline()
    except ImportError as exc:
        raise RuntimeError(
            f"HuggingFace transformers pipeline is unavailable: {exc}"
        ) from exc

    nlp = pipeline("text-generation")
    response = nlp(prompt, max_length=50)
    return response[0]['generated_text']
