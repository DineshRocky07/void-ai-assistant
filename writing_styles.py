STYLE = """
QDialog {
    background-color: #F7F8FC;
    font-family: Segoe UI;
}

QLabel {
    color: #252640;
    font-size: 14px;
}

QLabel#title {
    font-size: 19px;
    font-weight: bold;
    color: #6D28D9;
}

QLabel#note {
    font-size: 12px;
    color: #64748B;
}

QTextEdit {
    background-color: white;
    color: #1E293B;
    border: 1px solid #DDE1ED;
    border-radius: 12px;
    padding: 12px;
    font-size: 15px;
    selection-background-color: #C4B5FD;
}

QTextEdit:focus {
    border: 2px solid #8B5CF6;
}

QPushButton {
    background-color: #7C3AED;
    color: white;
    border: none;
    border-radius: 9px;
    padding: 10px 20px;
    font-size: 14px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #6D28D9;
}

QPushButton:pressed {
    background-color: #5B21B6;
}

QPushButton:disabled {
    background-color: #CBD5E1;
    color: #64748B;
}

QPushButton#cancel {
    background-color: #E9EAF2;
    color: #475569;
}

QPushButton#cancel:hover {
    background-color: #DDE0EB;
}
"""