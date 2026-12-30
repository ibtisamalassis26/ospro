from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QTextEdit,
    QPushButton
)

from PySide6.QtCore import QSettings


class NotesApp(QWidget):

    def __init__(self):

        super().__init__()

        self.settings = QSettings(
            "Pulsors",
            "Notes"
        )

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            20, 20, 20, 20
        )

        layout.setSpacing(12)

        title = QLabel("My Notes")

        layout.addWidget(title)

        self.editor = QTextEdit()

        self.editor.setPlaceholderText(
            "Start writing your notes..."
        )

        saved_text = self.settings.value(
            "saved_note",
            ""
        )

        self.editor.setPlainText(saved_text)

        layout.addWidget(self.editor)

        buttons = QHBoxLayout()

        save_button = QPushButton("Save Note")

        save_button.clicked.connect(
            self.save_note
        )

        clear_button = QPushButton("Clear")

        clear_button.clicked.connect(
            self.editor.clear
        )

        buttons.addWidget(save_button)
        buttons.addWidget(clear_button)
        buttons.addStretch()

        layout.addLayout(buttons)

        self.status = QLabel("Ready")

        layout.addWidget(self.status)

        self.editor.textChanged.connect(
            self.text_changed
        )

    def save_note(self):

        content = self.editor.toPlainText()

        self.settings.setValue(
            "saved_note",
            content
        )

        self.status.setText(
            "Note saved successfully."
        )

    def text_changed(self):

        words = len(
            self.editor.toPlainText().split()
        )

        self.status.setText(
            f"{words} words • Unsaved changes"
        )