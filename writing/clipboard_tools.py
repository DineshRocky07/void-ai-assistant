import sys
from PySide6.QtWidgets import QApplication

app = QApplication.instance() or QApplication(sys.argv)


def read_clipboard():
    return app.clipboard().text()

def write_clipboard(text: str):
    app.clipboard().setText(text)


if __name__ == "__main__":
    text = read_clipboard()
    print("Clipboard:", text)