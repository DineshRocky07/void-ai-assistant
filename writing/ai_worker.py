from PySide6.QtCore import QThread, Signal
from .writing_assistant import refine_text

class AIWorker(QThread):

    result_ready = Signal(str)
    error_occurred = Signal(str)

    def __init__(self, text):
        super().__init__()
        self.text = text

    def run(self):
        try:
            result = refine_text(self.text)

            self.result_ready.emit(result)

        except Exception as error:
            self.error_occurred.emit(
                type(error).__name__
            )