from .clipboard_tools import read_clipboard


def refine_text(text: str):
    if not text.strip():
        return "Clipboard is empty."

    # Defer model imports until the user approves a rewrite.
    from router import ask_ai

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