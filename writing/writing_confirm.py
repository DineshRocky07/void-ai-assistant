from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QTextEdit,
    QPushButton
)

from PySide6.QtCore import Qt
from .writing_styles import STYLE


class WritingConfirm(QDialog):

    def __init__(self, text):
        super().__init__()
        self.setStyleSheet(STYLE)
        self.setMinimumSize(450, 280)

        self.setWindowTitle("Queen Writing Assistant")
        self.resize(480, 320)

        self.setWindowFlag(Qt.WindowStaysOnTopHint)
        layout = QVBoxLayout(self)

        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        title = QLabel("👑 What should I improve?")
        title.setObjectName("title")
        layout.addWidget(title)

        self.editor = QTextEdit()
        self.editor.setPlainText(text)
        layout.addWidget(self.editor)

        note = QLabel(
            "Cloud and Auto modes may send text to Gemini."
        )
        note.setObjectName("note")
        note.setWordWrap(True)
        layout.addWidget(note)

        buttons = QHBoxLayout()

        improve = QPushButton("Improve")
        cancel = QPushButton("Cancel")
        cancel.setObjectName("cancel")

        improve.clicked.connect(self.accept)
        cancel.clicked.connect(self.reject)

        buttons.addWidget(improve)
        buttons.addWidget(cancel)

        layout.addLayout(buttons)