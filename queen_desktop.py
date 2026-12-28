"""VOID Queen desktop. Run with pythonw to avoid a console window."""
import math
import os
from pathlib import Path
import sys
import threading

from dotenv import load_dotenv
from PySide6.QtCore import Qt, QTimer, QPoint, QSettings, Signal, QLockFile, QDir, QProcess
from PySide6.QtGui import QIcon, QPainter, QPixmap, QTextCursor, QTextCharFormat
from PySide6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QMenu, QPushButton, QComboBox, QPlainTextEdit, QTextBrowser, QCheckBox, QMessageBox)
from queen_stream import stream, mood
from local_chat import local_model_name

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
POSES = ["Hello", "Blink", "Happy", "Teary", "Thinking", "Sleepy"]


def fit(widget, pos):
    screen = QApplication.screenAt(pos) or QApplication.primaryScreen()
    area = screen.availableGeometry()
    widget.move(max(area.left(), min(pos.x(), area.right()-widget.width()+1)),
                max(area.top(), min(pos.y(), area.bottom()-widget.height()+1)))


class Composer(QPlainTextEdit):
    submit = Signal()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key_Return, Qt.Key_Enter) and not event.modifiers() & Qt.ShiftModifier:
            if not event.isAutoRepeat():
                self.submit.emit()
            return
        super().keyPressEvent(event)


class Chat(QWidget):
    received = Signal(str, str)

    def __init__(self, queen):
        super().__init__(None, Qt.Window | Qt.WindowStaysOnTopHint)
        self.queen = queen
        self.settings = queen.settings
        self.setWindowTitle("VOID Queen  ·  Chat")
        self.setWindowIcon(queen.windowIcon())
        self.resize(375, 486)
        self.setMinimumSize(340, 405)
        self.busy = False
        self.dark = self.settings.value("dark", False, type=bool)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(8)

        def row():
            line = QHBoxLayout()
            line.setSpacing(6)
            layout.addLayout(line)
            return line

        def button(line, title, handler):
            btn = QPushButton(title)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(handler)
            line.addWidget(btn)
            return btn

        top = row()
        self.face = QLabel()
        top.addWidget(self.face)
        labels = QVBoxLayout()
        labels.setSpacing(0)
        title = QLabel("VOID Queen")
        title.setObjectName("title")
        labels.addWidget(title)
        self.model = QLabel()
        self.model.setObjectName("model")
        labels.addWidget(self.model)
        top.addLayout(labels, 1)
        self.theme = button(top, "Dark", self.toggle)
        self.clear = button(top, "New chat", self.reset)
        bar = row()
        self.mode = QComboBox()
        self.mode.addItems(["Local", "Auto", "Cloud"])
        self.mode.setCurrentText(self.settings.value("mode", "Local"))
        bar.addWidget(self.mode)
        self.remember = QCheckBox("Remember mode")
        self.remember.setChecked(self.settings.contains("mode"))
        bar.addWidget(self.remember)
        bar.addStretch()
        self.copy = button(bar, "Copy reply", self.copy_reply)
        self.note = QLabel()
        self.note.setObjectName("note")
        self.note.setWordWrap(True)
        layout.addWidget(self.note)
        self.log = QTextBrowser()
        self.log.setOpenLinks(False)
        self.log.setUndoRedoEnabled(False)
        layout.addWidget(self.log, 1)
        self.status = QLabel()
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        bottom = row()
        self.entry = Composer()
        self.entry.setFixedHeight(66)
        self.entry.setPlaceholderText("Message Queen…")
        self.entry.setTabChangesFocus(True)
        bottom.addWidget(self.entry, 1)
        self.send = button(bottom, "Send", self.submit)
        self.send.setObjectName("send")
        self.send.setFixedHeight(48)
        self.entry.submit.connect(self.submit)
        self.mode.currentTextChanged.connect(self.reset)
        self.remember.toggled.connect(self.save_mode)
        self.received.connect(self.update_reply)
        self.paint_theme()
        self.reset()

    def save_mode(self):
        if self.remember.isChecked():
            self.settings.setValue("mode", self.mode.currentText())
        else:
            self.settings.remove("mode")
        self.settings.sync()

    def toggle(self):
        self.dark = not self.dark
        self.settings.setValue("dark", self.dark)
        self.paint_theme()

    def paint_theme(self):
        bg, fg, card, line, accent = (
            ("#27233c","#faf6ff","#36314e","#5c5378","#d0baff") if self.dark else
            ("#f6f2ff","#322651","#ffffff","#ded4f4","#6f44b3"))
        self.theme.setText("Light" if self.dark else "Dark")
        self.setStyleSheet(f"""
            QWidget {{background:{bg};color:{fg};font: 13px 'Segoe UI';}}
            QLabel#title {{font-size:19px; font-weight:700;}}
            QLabel#model,QLabel#note {{font-size:12px;color:{accent};}}
            QPushButton,QComboBox,QTextBrowser,QPlainTextEdit {{
                border:1px solid {line};border-radius:9px;background:{card};padding:6px;}}
            QTextBrowser,QPlainTextEdit {{font-size:15px;padding:10px;}}
            QPushButton:hover,QPlainTextEdit:focus {{border:1px solid {accent};}}
            QPushButton#send {{background:#7542c8;color:white;font-weight:600;padding:12px;}}
            QPushButton:disabled {{color:#998ead;}}
        """)

    def reset(self):
        self.save_mode()
        self.turns = []
        self.last = ""
        self.entry.clear()
        self.copy.setEnabled(False)
        self.log.clear()
        self.add("Queen", "Hi Rocky ♡  How’s your day going?")
        self.status.setText("Enter to send  ·  Shift + Enter for a new line")
        mode = self.mode.currentText()
        local = mode == "Local" or (mode == "Auto" and not (
            os.getenv("CLOUD_MODEL") and os.getenv("GEMINI_API_KEY")))
        self.set_model(local_model_name() if local else os.getenv("CLOUD_MODEL", "Gemini"))
        self.note.setText("On this PC only. Switching modes clears the chat." if mode == "Local"
                          else "Gemini may receive chat and PC readings. Cloud use may cost money.")
        self.queen.show_pose(0)
        self.entry.setFocus()

    def set_model(self, name):
        self.model.setText(name.split("/")[-1][:22])
        self.model.setToolTip(name)

    def add(self, who, text):
        self.log.moveCursor(QTextCursor.End)
        if not self.log.document().isEmpty():
            self.log.insertPlainText("\n\n")
        self.log.insertHtml('<b style="color:#9161d5">' + who + '</b>')
        self.log.setCurrentCharFormat(QTextCharFormat())
        self.log.insertPlainText("\n" + text)
        self.log.ensureCursorVisible()

    def copy_reply(self):
        QApplication.clipboard().setText(self.last)
        self.status.setText("Copied your latest reply.")

    def submit(self):
        question = self.entry.toPlainText().strip()
        if self.busy or not question:
            return
        if len(question) > 4000:
            self.status.setText("Please keep your message under 4,001 characters.")
            return
        self.busy = True
        self.tool_names = []
        self.local_check = False
        self.question = question
        self.entry.clear()
        self.add("You", question)
        self.add("Queen", "")
        self.last = ""
        self.copy.setEnabled(False)
        self.status.setText("Thinking…")
        self.queen.show_pose(4)
        for w in (self.mode, self.send, self.clear):
            w.setEnabled(False)
        args = (self.mode.currentText(), question, self.turns[:])
        threading.Thread(target=self.generate, args=args, daemon=True).start()

    def generate(self, mode, question, turns):
        try:
            for kind, value in stream(mode, question, turns):
                self.received.emit(kind, value)
            self.received.emit("done", "")
        except Exception as error:
            self.received.emit("error", type(error).__name__)

    def update_reply(self, kind, value):
        if kind == "model":
            self.local_check = value == "Local PC"
            self.set_model(value)
            return
        if kind == "tool":
            self.tool_names.append(value)
            self.status.setText("Running " + value + "...")
            return
        if kind == "text":
            self.last += value
            self.log.moveCursor(QTextCursor.End)
            self.log.setCurrentCharFormat(QTextCharFormat())
            self.log.insertPlainText(value)
            self.log.ensureCursorVisible()
            self.status.setText("Writing…")
            return
        self.busy = False
        for w in (self.mode, self.send, self.clear):
            w.setEnabled(True)
        if kind == "done" and self.last.strip():
            if not self.local_check:
                self.turns = (self.turns + [(self.question, self.last)])[-4:]
            self.copy.setEnabled(True)
            self.status.setText("Used " + ", ".join(self.tool_names) if self.tool_names else "Ready  ·  Select any text or copy the last reply.")
            self.queen.show_pose(mood(self.question))
        else:
            self.log.moveCursor(QTextCursor.End)
            self.log.insertPlainText("\n[Reply interrupted]" if self.last else "I couldn’t connect.")
            self.status.setText("Check Ollama or Gemini settings. " + value)
            if not self.entry.toPlainText():
                self.entry.setPlainText(self.question)
            self.queen.show_pose(3)
        self.entry.setFocus()

    def closeEvent(self, event):
        self.settings.setValue("chat_pos", self.pos())
        self.hide()
        event.ignore()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.close()
        else:
            super().keyPressEvent(event)


class Queen(QWidget):
    def __init__(self, settings):
        super().__init__(None, Qt.FramelessWindowHint | Qt.Tool | Qt.WindowStaysOnTopHint)
        self.settings = settings
        self.setWindowTitle("VOID Queen")
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setCursor(Qt.PointingHandCursor)
        self.setToolTip("Click to chat · Drag to move · Right-click for options")
        sheet = QPixmap(str(ROOT / "assets" / "queen.png"))
        if sheet.isNull():
            raise RuntimeError("Missing Queen artwork")
        self.frames = [sheet.copy((i%3)*512+68, (i//3)*512, 395, 506) for i in range(6)]
        self.setWindowIcon(QIcon(self.frames[0]))
        self.phase = 0
        self.dragging = False
        self.anchor = None
        self.chat = None
        self.show_pose(0)
        self.set_size(settings.value("size", 160, type=int))
        area = QApplication.primaryScreen().availableGeometry()
        fit(self, settings.value("pos", area.bottomRight()-QPoint(self.width()+28, self.height()+22)))
        self.chat = Chat(self)
        self.show_pose(0)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)
        self.timer.start(50)

    def set_size(self, height):
        self.setFixedSize(round(height*395/506), height+12)
        self.settings.setValue("size", height)
        fit(self, self.pos())

    def show_pose(self, pose):
        self.pose = pose
        if self.chat:
            self.chat.face.setPixmap(self.frames[pose].scaledToHeight(48, Qt.SmoothTransformation))
        self.update()

    def animate(self):
        self.phase = (self.phase + 1) % 320
        self.update()

    def paintEvent(self, event):
        frame = 1 if self.pose == 0 and self.phase % 80 < 4 else self.pose
        painter = QPainter(self)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        painter.drawPixmap(0, 6+round(4*math.sin(self.phase*math.pi/32)),
                           self.width(), self.height()-12, self.frames[frame])
        painter.end()

    def open_chat(self):
        if not self.chat.isVisible():
            pos = self.settings.value("chat_pos", self.pos()+QPoint(-self.chat.width()-10,
                                       self.height()-self.chat.height()))
            fit(self.chat, pos)
        self.chat.showNormal()
        self.chat.raise_()
        self.chat.activateWindow()
        self.chat.entry.setFocus()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.anchor = e.globalPosition().toPoint()
            self.origin = self.pos()
            self.dragging = False

    def mouseMoveEvent(self, e):
        if self.anchor is None or not e.buttons() & Qt.LeftButton:
            return
        delta = e.globalPosition().toPoint()-self.anchor
        if delta.manhattanLength() >= QApplication.startDragDistance():
            self.dragging = True
        if self.dragging:
            fit(self, self.origin + delta)

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.LeftButton and self.anchor is not None:
            self.anchor = None
            self.settings.setValue("pos", self.pos())
            if not self.dragging:
                self.open_chat()

    def contextMenuEvent(self, e):
        menu = QMenu(self)
        menu.addAction("Open chat", self.open_chat)
        expressions = menu.addMenu("Expression")
        for i, name in enumerate(POSES):
            expressions.addAction(name, lambda checked=False, n=i: self.show_pose(n))
        sizes = menu.addMenu("Avatar size")
        for label, h in [("Small", 112), ("Medium", 160), ("Large", 218)]:
            sizes.addAction(label, lambda checked=False, n=h: self.set_size(n))
        pin = menu.addAction("Always on top")
        pin.setCheckable(True)
        pin.setChecked(bool(self.windowFlags() & Qt.WindowStaysOnTopHint))
        pin.toggled.connect(self.pin)
        menu.addSeparator()
        menu.addAction("Exit Queen", QApplication.quit)
        menu.exec(e.globalPos())
        menu.deleteLater()

    def pin(self, enabled):
        for w in (self, self.chat):
            shown = w.isVisible()
            w.setWindowFlag(Qt.WindowStaysOnTopHint, enabled)
            if shown:
                w.show()

    def save(self):
        self.settings.setValue("pos", self.pos())
        if self.chat.isVisible():
            self.settings.setValue("chat_pos", self.chat.pos())
        self.settings.sync()


def start_writer(app):
    """Keep one writing helper alive for this Queen session."""
    writer = QProcess(app)
    writer.setWorkingDirectory(str(ROOT))
    writer.setProgram(sys.executable)
    writer.setArguments([str(ROOT / "hotkey.py")])
    stopping = False

    def finished(code, status):
        if stopping:
            return
        if code == 2 and status == QProcess.ExitStatus.NormalExit:
            message = ("Windows could not register Ctrl+Shift+Q. Close any separate "
                       "hotkey.py window or conflicting app, then restart Queen.")
        else:
            message = "The writing helper stopped. Restart Queen to try again."
        QMessageBox.warning(None, "Queen writing shortcut", message)

    def failed(error):
        if not stopping and error == QProcess.ProcessError.FailedToStart:
            QMessageBox.warning(None, "Queen writing shortcut",
                                "Could not start the writing helper. Check the Python environment.")

    def stop_writer():
        nonlocal stopping
        stopping = True
        if writer.state() != QProcess.ProcessState.NotRunning:
            writer.terminate()
            if not writer.waitForFinished(1500):
                writer.kill()
                writer.waitForFinished(1000)

    writer.finished.connect(finished)
    writer.errorOccurred.connect(failed)
    app.aboutToQuit.connect(stop_writer)
    writer.start()
    return writer


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    settings = QSettings("VOID", "Queen")
    lock = QLockFile(QDir.tempPath() + "/void-queen-desktop.lock")
    if not lock.tryLock(0):
        settings.setValue("open", True)
        settings.sync()
        sys.exit(0)
    queen = Queen(settings)
    queen.show()
    writer = start_writer(app)
    if "--avatar-only" not in sys.argv:
        queen.open_chat()

    def check_launch():
        settings.sync()
        if settings.value("open", False, type=bool):
            settings.remove("open")
            queen.open_chat()

    launch_timer = QTimer()
    launch_timer.timeout.connect(check_launch)
    launch_timer.start(900)
    app.aboutToQuit.connect(queen.save)
    sys.exit(app.exec())
