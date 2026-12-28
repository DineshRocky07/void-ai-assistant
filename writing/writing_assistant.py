from .clipboard_tools import read_clipboard
from router import ask_ai

def refine_text(text: str):
    if not text.strip():
        return "Clipboard is empty."

    prompt = f"""
    Improve the grammar, spelling and clarity
    of the following text.

    Preserve the original meaning.
    Return only the improved text.

    Text:
    {text}
    """
    return ask_ai(prompt)

if __name__ == "__main__":
    text = read_clipboard()

    result = refine_text(text)

    print("Original:", text)
    print("Improved:", result)