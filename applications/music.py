from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QProgressBar
)

from PySide6.QtCore import Qt, QTimer


class MusicApp(QWidget):

    def __init__(self):

        super().__init__()

        self.tracks = [
            ("Midnight Pulse", 180),
            ("Lavender Sky", 215),
            ("Digital Dreams", 195),
            ("Ocean Waves", 240)
        ]

        self.current_track = 0

        self.position = 0

        self.playing = False

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            30, 25, 30, 25
        )

        layout.setSpacing(18)

        self.artwork = QLabel(
            "<span style='font-size:65px;'>🎵</span>"
        )

        self.artwork.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(self.artwork)

        self.track_name = QLabel()

        self.track_name.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(self.track_name)

        self.progress = QProgressBar()

        self.progress.setTextVisible(False)

        self.progress.setFixedHeight(9)

        self.progress.setStyleSheet("""
            QProgressBar {
                background-color: #CBD5E1;
                border: none;
                border-radius: 4px;
            }

            QProgressBar::chunk {
                background-color: #8B5CF6;
                border-radius: 4px;
            }
        """)

        layout.addWidget(self.progress)

        self.time_label = QLabel()

        self.time_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(self.time_label)

        controls = QHBoxLayout()

        self.previous_button = QPushButton(
            "Previous"
        )

        self.play_button = QPushButton(
            "Play"
        )

        self.next_button = QPushButton(
            "Next"
        )

        self.previous_button.clicked.connect(
            self.previous_track
        )

        self.play_button.clicked.connect(
            self.toggle_play
        )

        self.next_button.clicked.connect(
            self.next_track
        )

        controls.addWidget(self.previous_button)
        controls.addWidget(self.play_button)
        controls.addWidget(self.next_button)

        layout.addLayout(controls)

        self.status = QLabel(
            "Simulated audio playback"
        )

        self.status.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(self.status)

        self.timer = QTimer(self)

        self.timer.timeout.connect(
            self.advance
        )

        self.update_track()

    def format_time(self, seconds):

        minutes = seconds // 60
        seconds = seconds % 60

        return f"{minutes:02d}:{seconds:02d}"

    def update_track(self):

        name, duration = self.tracks[
            self.current_track
        ]

        self.track_name.setText(
            f"<h2>{name}</h2>"
        )

        self.progress.setRange(
            0, duration
        )

        self.progress.setValue(
            self.position
        )

        self.time_label.setText(
            f"{self.format_time(self.position)}"
            f" / {self.format_time(duration)}"
        )

    def toggle_play(self):

        self.playing = not self.playing

        if self.playing:

            self.timer.start(1000)

            self.play_button.setText("Pause")

            self.status.setText(
                "Playing in background"
            )

        else:

            self.timer.stop()

            self.play_button.setText("Play")

            self.status.setText("Paused")

    def advance(self):

        self.position += 1

        duration = self.tracks[
            self.current_track
        ][1]

        if self.position >= duration:

            self.next_track()

        else:

            self.update_track()

    def next_track(self):

        self.current_track = (
            self.current_track + 1
        ) % len(self.tracks)

        self.position = 0

        self.update_track()

    def previous_track(self):

        self.current_track = (
            self.current_track - 1
        ) % len(self.tracks)

        self.position = 0

        self.update_track()