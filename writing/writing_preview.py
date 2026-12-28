from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QTextEdit,
    QPushButton
)

from PySide6.QtCore import Qt
from .clipboard_tools import write_clipboard

from .ai_worker import AIWorker
from .writing_styles import STYLE


class WritingPreview(QDialog):

    def __init__(self, text):
        super().__init__()
        self.setStyleSheet(STYLE)
        self.setMinimumSize(450, 280)

        self.setWindowTitle("Queen · Writing Assistant")
        self.resize(480, 320)

        self.setWindowFlag(Qt.WindowStaysOnTopHint)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)
        title = QLabel("👑 Improved text")
        title.setObjectName("title")
        layout.addWidget(title)
        self.editor = QTextEdit()
        self.editor.setPlainText("Queen is thinking...")
        self.editor.setReadOnly(True)

        layout.addWidget(self.editor)

        buttons = QHBoxLayout()
        self.copy_button = QPushButton("Copy")
        self.copy_button.setEnabled(False)
        self.copy_button.clicked.connect(self.copy_text)

        self.replace_button = QPushButton("Replace")
        self.replace_button.setEnabled(False)
        self.replace_button.clicked.connect(self.replace_text)

        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.clicked.connect(self.reject)
        self.cancel_button.setObjectName("cancel")

        buttons.addWidget(self.copy_button)
        buttons.addWidget(self.replace_button)
        buttons.addWidget(self.cancel_button)
        layout.addLayout(buttons)

        self.worker = AIWorker(text)
        self.worker.result_ready.connect(self.show_result)
        self.worker.error_occurred.connect(self.show_error)
        self.worker.start()

    def show_result(self, result):
        self.editor.setPlainText(result)
        self.editor.setReadOnly(False)
        self.copy_button.setEnabled(True)
        self.replace_button.setEnabled(True)


    def show_error(self, error):
        self.editor.setPlainText(
            f"Something went wrong: {error}"
        )


    def reject(self):
        if self.worker.isRunning():
            return

        super().reject()


    def copy_text(self):
        if self.worker.isRunning():
            return

        text = self.editor.toPlainText()
        write_clipboard(text)
        self.accept()

    def replace_text(self):
        if self.worker.isRunning():
            return

        if not self.editor.toPlainText().strip():
            return

        self.done(2)


if __name__ == "__main__":
    window = WritingPreview(
        "Hello Rocky! Your improved text appears here."
    )

    window.exec()