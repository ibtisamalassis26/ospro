import csv
import time
from datetime import datetime
from pathlib import Path

import psutil

from PySide6.QtCore import Qt, QTimer

from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QProgressBar,
    QSpinBox,
    QMessageBox,
    QAbstractItemView,
    QFrame,
)

from mac_lab import Laboratory as MacLaboratory


# ==========================================================
# PULSORS RECORDING CONFIGURATION
# ==========================================================

DATA_DIRECTORY = Path(__file__).resolve().parent / "data"

UNIT_MS = 50

APPLICATIONS = {
    "Chrome": {
        "queue": 2,
        "algorithm": "RR (4)",
        "prefix": "C",
    },
    "Finder": {
        "queue": 2,
        "algorithm": "RR (4)",
        "prefix": "F",
    },
    "Music": {
        "queue": 1,
        "algorithm": "RR (2)",
        "prefix": "M",
    },
    "Notes": {
        "queue": 2,
        "algorithm": "RR (4)",
        "prefix": "N",
    },
    "Backup": {
        "queue": 3,
        "algorithm": "FCFS",
        "prefix": "B",
    },
    "PhotosAnalysis": {
        "queue": 3,
        "algorithm": "FCFS",
        "prefix": "P",
    },
}


# ==========================================================
# APPLICATION IDENTIFICATION
# ==========================================================

def identify_application(name):

    if name == "Google Chrome":
        return "Chrome"

    if name.startswith("Google Chrome Helper"):
        return "Chrome"

    mapping = {
        "Finder": "Finder",
        "Music": "Music",
        "Notes": "Notes",
        "backupd": "Backup",
        "photoanalysisd": "PhotosAnalysis",
    }

    return mapping.get(name)


# ==========================================================
# READ CPU CONSUMPTION
# ==========================================================

def cpu_snapshot():

    snapshot = {}

    for process in psutil.process_iter():

        try:

            name = process.name()

            application = identify_application(name)

            if application is None:
                continue

            created = process.create_time()

            cpu = process.cpu_times()

            total = cpu.user + cpu.system

            key = (
                application,
                process.pid,
                created,
            )

            snapshot[key] = total

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess,
            OSError,
        ):
            continue

    return snapshot


# ==========================================================
# CONVERT RECORDING INTO MLQ WORKLOADS
# ==========================================================

def convert_recording(records):

    totals = {
        app: 0.0 for app in APPLICATIONS
    }

    assigned = {
        app: 0 for app in APPLICATIONS
    }

    counters = {
        app: 0 for app in APPLICATIONS
    }

    rows = []

    for start_ms, app, cpu_ms in records:

        totals[app] += cpu_ms

        units = int(
            totals[app] / UNIT_MS + 0.5
        )

        burst = units - assigned[app]

        if burst <= 0:
            continue

        assigned[app] = units

        counters[app] += 1

        config = APPLICATIONS[app]

        pid = (
            config["prefix"]
            + str(counters[app])
        )

        arrival = int(start_ms // UNIT_MS)

        if arrival > 999:

            raise ValueError(
                "Recording exceeds the laboratory's "
                "arrival-time limit. Try a shorter recording."
            )

        rows.append(
            (
                pid,
                arrival,
                burst,
                config["queue"],
            )
        )

    total_burst = sum(
        row[2] for row in rows
    )

    if total_burst > 2000:

        raise ValueError(
            "The recording contains too much CPU work. "
            "Please record a shorter session."
        )

    return rows


# ==========================================================
# REAL CPU RECORDING WINDOW
# ==========================================================

class RecordingWindow(QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.setWindowTitle(
            "Pulsors — Real CPU Recording"
        )

        self.resize(880, 680)

        self.setMinimumSize(700, 560)

        self.records = []

        self.result_rows = []

        self.previous = {}

        self.totals = {
            app: 0.0 for app in APPLICATIONS
        }

        self.sample_count = 0

        self.started_at = 0.0

        self.previous_time = 0.0

        self.saved_path = None

        self.timer = QTimer(self)

        self.timer.setInterval(1000)

        self.timer.setTimerType(
            Qt.TimerType.PreciseTimer
        )

        self.timer.timeout.connect(
            self.collect_sample
        )

        self.create_interface()

        self.apply_style()

        self.update_table({})


    # ======================================================
    # USER INTERFACE
    # ======================================================

    def create_interface(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            24, 22, 24, 22
        )

        layout.setSpacing(14)

        title = QLabel(
            "Real CPU Recording"
        )

        title.setObjectName("Title")

        layout.addWidget(title)

        description = QLabel(
            "Capture CPU consumption from selected "
            "Mac applications and replay it using "
            "Multilevel Queue Scheduling."
        )

        description.setWordWrap(True)

        description.setObjectName(
            "Description"
        )

        layout.addWidget(description)


        # Recording controls

        controls = QHBoxLayout()

        controls.addWidget(
            QLabel("Recording duration")
        )

        self.duration = QSpinBox()

        self.duration.setRange(5, 45)

        self.duration.setValue(30)

        self.duration.setSuffix(" seconds")

        controls.addWidget(self.duration)

        controls.addStretch()

        self.start_button = QPushButton(
            "▶  Start Recording"
        )

        self.start_button.setObjectName(
            "StartButton"
        )

        self.start_button.clicked.connect(
            self.start_recording
        )

        controls.addWidget(
            self.start_button
        )

        self.stop_button = QPushButton(
            "■  Stop"
        )

        self.stop_button.setObjectName(
            "StopButton"
        )

        self.stop_button.setEnabled(False)

        self.stop_button.clicked.connect(
            self.stop_recording
        )

        controls.addWidget(
            self.stop_button
        )

        layout.addLayout(controls)


        # Statistics cards

        cards = QHBoxLayout()

        self.samples_value = self.create_card(
            "Samples",
            "0 / 30",
            cards,
        )

        self.cpu_value = self.create_card(
            "Recorded CPU Time",
            "0.00 ms",
            cards,
        )

        self.jobs_value = self.create_card(
            "Generated CPU Bursts",
            "0",
            cards,
        )

        layout.addLayout(cards)


        # Progress bar

        self.progress = QProgressBar()

        self.progress.setRange(0, 30)

        self.progress.setValue(0)

        self.progress.setTextVisible(True)

        layout.addWidget(self.progress)

        self.duration.valueChanged.connect(
            self.update_duration
        )


        # Live table

        self.table = QTableWidget(
            len(APPLICATIONS),
            5,
        )

        self.table.setHorizontalHeaderLabels(
            [
                "Application",
                "Queue",
                "Algorithm*",
                "Last CPU (ms)",
                "Total CPU (ms)",
            ]
        )

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.table.horizontalHeader().setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.ResizeToContents,
        )

        self.table.verticalHeader().setVisible(
            False
        )

        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.NoSelection
        )

        self.table.setAlternatingRowColors(
            True
        )

        self.table.verticalHeader().setDefaultSectionSize(
            40
        )

        layout.addWidget(
            self.table,
            1,
        )


        # Explanation

        information = QLabel(
            "* Default Pulsors algorithms. "
            "Q1 and Q2 use the laboratory's configured "
            "Round Robin quanta during simulation.\n"
            "1 simulation unit = 50 ms of recorded CPU time. "
            "Queue assignments follow the Pulsors model."
        )

        information.setObjectName(
            "Description"
        )

        information.setWordWrap(True)

        layout.addWidget(information)


        # Status

        self.status = QLabel(
            "Ready to record."
        )

        self.status.setObjectName("Status")

        self.status.setWordWrap(True)

        layout.addWidget(self.status)


        # Bottom buttons

        bottom = QHBoxLayout()

        self.close_button = QPushButton(
            "Close"
        )

        self.close_button.setObjectName(
            "SecondaryButton"
        )

        self.close_button.clicked.connect(
            self.reject
        )

        bottom.addWidget(
            self.close_button
        )

        bottom.addStretch()

        self.save_button = QPushButton(
            "Save CSV"
        )

        self.save_button.setEnabled(False)

        self.save_button.clicked.connect(
            self.save_recording
        )

        bottom.addWidget(
            self.save_button
        )

        self.import_button = QPushButton(
            "Send to Laboratory  →"
        )

        self.import_button.setEnabled(False)

        self.import_button.clicked.connect(
            self.send_to_laboratory
        )

        bottom.addWidget(
            self.import_button
        )

        layout.addLayout(bottom)


    # ======================================================
    # STATISTICS CARD
    # ======================================================

    def create_card(
        self,
        title,
        value,
        parent_layout,
    ):

        frame = QFrame()

        frame.setObjectName("Card")

        card_layout = QVBoxLayout(frame)

        card_layout.setContentsMargins(
            12, 10, 12, 10
        )

        label = QLabel(title)

        label.setObjectName("CardTitle")

        label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        number = QLabel(value)

        number.setObjectName("CardValue")

        number.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        card_layout.addWidget(label)

        card_layout.addWidget(number)

        parent_layout.addWidget(frame)

        return number


    # ======================================================
    # RECORDING DURATION
    # ======================================================

    def update_duration(self, value):

        if not self.records:

            self.progress.setRange(0, value)

            self.samples_value.setText(
                f"0 / {value}"
            )


    # ======================================================
    # START RECORDING
    # ======================================================

    def start_recording(self):

        if self.timer.isActive():
            return

        if self.records and self.saved_path is None:

            answer = QMessageBox.question(
                self,
                "Unsaved recording",
                "Discard the unsaved recording "
                "and start again?",
            )

            if answer != QMessageBox.StandardButton.Yes:
                return

        self.records.clear()

        self.result_rows = []

        self.saved_path = None

        self.sample_count = 0

        self.totals = {
            app: 0.0 for app in APPLICATIONS
        }

        self.progress.setRange(
            0,
            self.duration.value(),
        )

        self.progress.setValue(0)

        self.samples_value.setText(
            f"0 / {self.duration.value()}"
        )

        self.cpu_value.setText("0.00 ms")

        self.jobs_value.setText("0")

        self.update_table({})

        self.previous = cpu_snapshot()

        self.started_at = time.monotonic()

        self.previous_time = self.started_at

        self.start_button.setEnabled(False)

        self.stop_button.setEnabled(True)

        self.duration.setEnabled(False)

        self.import_button.setEnabled(False)

        self.save_button.setEnabled(False)

        self.status.setText(
            "● Recording in progress. "
            "Use Chrome, Music, Finder or Notes normally."
        )

        self.status.setStyleSheet(
            "color: #059669; font-weight: 600;"
        )

        self.timer.start()


    # ======================================================
    # COLLECT ONE SAMPLE
    # ======================================================

    def collect_sample(self):

        if not self.timer.isActive():
            return

        current = cpu_snapshot()

        current_time = time.monotonic()

        start_ms = round(
            (
                self.previous_time
                - self.started_at
            ) * 1000
        )

        if start_ms > 49950:

            self.stop_recording()

            return

        sample = {
            app: 0.0 for app in APPLICATIONS
        }

        for key, cpu_total in current.items():

            if key not in self.previous:
                continue

            application = key[0]

            difference = max(
                0.0,
                cpu_total - self.previous[key],
            )

            sample[application] += (
                difference * 1000
            )

        self.previous = current

        self.previous_time = current_time

        self.sample_count += 1

        for app, cpu_ms in sample.items():

            cpu_ms = round(cpu_ms, 2)

            self.totals[app] += cpu_ms

            if cpu_ms > 0:

                self.records.append(
                    (
                        start_ms,
                        app,
                        cpu_ms,
                    )
                )

        self.update_table(sample)

        self.progress.setValue(
            self.sample_count
        )

        self.samples_value.setText(
            f"{self.sample_count} / "
            f"{self.duration.value()}"
        )

        total_cpu = sum(
            self.totals.values()
        )

        self.cpu_value.setText(
            f"{total_cpu:,.2f} ms"
        )

        try:

            jobs = convert_recording(
                self.records
            )

            self.jobs_value.setText(
                str(len(jobs))
            )

        except ValueError:

            self.jobs_value.setText(
                "Limit reached"
            )

        if self.sample_count >= self.duration.value():

            self.stop_recording()


    # ======================================================
    # UPDATE LIVE TABLE
    # ======================================================

    def update_table(self, sample):

        for row, app in enumerate(APPLICATIONS):

            configuration = APPLICATIONS[app]

            current_cpu = sample.get(
                app,
                0.0,
            )

            total_cpu = self.totals.get(
                app,
                0.0,
            )

            values = [
                app,
                f"Q{configuration['queue']}",
                configuration["algorithm"],
                f"{current_cpu:.2f}",
                f"{total_cpu:.2f}",
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(
                    str(value)
                )

                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )

                self.table.setItem(
                    row,
                    column,
                    item,
                )


    # ======================================================
    # STOP RECORDING
    # ======================================================

    def stop_recording(self):

        self.timer.stop()

        self.start_button.setEnabled(True)

        self.stop_button.setEnabled(False)

        self.duration.setEnabled(True)

        self.start_button.setText(
            "▶  Record Again"
        )

        if not self.records:

            self.status.setText(
                "No CPU activity was captured. "
                "Try using Chrome during recording."
            )

            self.status.setStyleSheet(
                "color: #D97706;"
            )

            return

        self.save_button.setEnabled(True)

        self.save_recording()

        try:

            self.result_rows = convert_recording(
                self.records
            )

        except ValueError as error:

            self.result_rows = []

            self.status.setText(str(error))

            self.status.setStyleSheet(
                "color: #DC2626;"
            )

            return

        self.import_button.setEnabled(
            bool(self.result_rows)
        )

        if not self.result_rows:

            self.status.setText(
                "CPU activity was too small to produce "
                "a simulation unit. Try a longer recording."
            )

            return

        if self.saved_path:

            self.status.setText(
                f"Recording complete. "
                f"{len(self.result_rows)} CPU bursts generated. "
                f"Saved as {self.saved_path.name}"
            )

            self.status.setStyleSheet(
                "color: #059669; font-weight: 600;"
            )


    # ======================================================
    # SAVE CSV
    # ======================================================

    def save_recording(self):

        if not self.records:
            return

        if self.saved_path is not None:

            self.status.setText(
                f"Already saved at {self.saved_path}"
            )

            return

        try:

            DATA_DIRECTORY.mkdir(
                parents=True,
                exist_ok=True,
            )

            timestamp = datetime.now().strftime(
                "%Y%m%d-%H%M%S-%f"
            )

            path = DATA_DIRECTORY / (
                f"pulsors-{timestamp}.csv"
            )

            with path.open(
                "x",
                newline="",
                encoding="utf-8",
            ) as file:

                writer = csv.writer(file)

                writer.writerow(
                    [
                        "start_ms",
                        "app",
                        "cpu_ms",
                    ]
                )

                writer.writerows(
                    self.records
                )

            self.saved_path = path

            self.status.setText(
                f"Saved successfully at {path}"
            )

            self.status.setStyleSheet(
                "color: #059669;"
            )

        except OSError as error:

            self.status.setText(
                f"Could not save recording: {error}"
            )

            self.status.setStyleSheet(
                "color: #DC2626;"
            )


    # ======================================================
    # SEND WORKLOADS TO LABORATORY
    # ======================================================

    def send_to_laboratory(self):

        if not self.result_rows:
            return

        total = sum(
            row[2] for row in self.result_rows
        )

        answer = QMessageBox.question(
            self,
            "Import Recorded Workload",
            f"Generated CPU bursts: {len(self.result_rows)}\n"
            f"Total simulation CPU units: {total}\n"
            f"Recorded samples: {self.sample_count}\n\n"
            "Replace the current laboratory workload "
            "with this recording?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if answer == QMessageBox.StandardButton.Yes:

            self.accept()


    # ======================================================
    # CLOSE WINDOW SAFELY
    # ======================================================

    def reject(self):

        if self.timer.isActive():

            self.stop_recording()

        if self.records and self.saved_path is None:

            answer = QMessageBox.question(
                self,
                "Unsaved recording",
                "The recording could not be saved. "
                "Close and discard it?",
            )

            if answer != QMessageBox.StandardButton.Yes:
                return

        super().reject()


    # ======================================================
    # LIGHT AND DARK MODE
    # ======================================================

    def apply_style(self):

        parent = self.parentWidget()

        dark = (
            parent.palette().window().color().lightness()
            < 128
            if parent is not None
            else False
        )

        if dark:

            background = "#111827"
            surface = "#1E293B"
            alternate = "#253247"
            text = "#F1F5F9"
            muted = "#CBD5E1"
            border = "#374151"
            accent = "#A5B4FC"

        else:

            background = "#F1F5F9"
            surface = "#FFFFFF"
            alternate = "#F8FAFC"
            text = "#172033"
            muted = "#64748B"
            border = "#DCE3ED"
            accent = "#4F46E5"

        self.setStyleSheet(
            f"""
            QDialog {{
                background-color: {background};
            }}

            QLabel {{
                color: {text};
                background: transparent;
                font-size: 13px;
            }}

            QLabel#Title {{
                font-size: 25px;
                font-weight: 700;
            }}

            QLabel#Description {{
                font-size: 12px;
                color: {muted};
            }}

            QLabel#Status {{
                color: {accent};
                font-size: 13px;
                font-weight: 600;
            }}

            QFrame#Card {{
                background-color: {surface};
                border: 1px solid {border};
                border-radius: 12px;
            }}

            QLabel#CardTitle {{
                color: {muted};
                font-size: 12px;
            }}

            QLabel#CardValue {{
                color: {accent};
                font-size: 22px;
                font-weight: 700;
            }}

            QPushButton {{
                background-color: #6366F1;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 15px;
                font-size: 13px;
                font-weight: 600;
            }}

            QPushButton:hover {{
                background-color: #4F46E5;
            }}

            QPushButton#StartButton {{
                background-color: #059669;
            }}

            QPushButton#StartButton:hover {{
                background-color: #047857;
            }}

            QPushButton#StopButton {{
                background-color: #DC2626;
            }}

            QPushButton#StopButton:hover {{
                background-color: #B91C1C;
            }}

            QPushButton#SecondaryButton {{
                background-color: #64748B;
            }}

            QPushButton:disabled,
            QPushButton#StartButton:disabled,
            QPushButton#StopButton:disabled {{
                background-color: #94A3B8;
                color: #E2E8F0;
            }}

            QSpinBox {{
                background-color: {surface};
                color: {text};
                border: 1px solid {border};
                border-radius: 7px;
                padding: 7px;
                min-width: 110px;
            }}

            QTableWidget {{
                background-color: {surface};
                alternate-background-color: {alternate};
                color: {text};
                border: 1px solid {border};
                border-radius: 10px;
                gridline-color: {border};
                font-size: 13px;
            }}

            QHeaderView::section {{
                background-color: {surface};
                color: {text};
                border: none;
                border-bottom: 1px solid {border};
                padding: 9px;
                font-weight: 600;
            }}

            QProgressBar {{
                background-color: {surface};
                color: {text};
                border: 1px solid {border};
                border-radius: 8px;
                min-height: 20px;
                text-align: center;
            }}

            QProgressBar::chunk {{
                background-color: #818CF8;
                border-radius: 7px;
            }}
            """
        )


# ==========================================================
# INTEGRATION WITH EXISTING LABORATORY
# ==========================================================

class Laboratory(MacLaboratory):

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        recording_bar = QFrame()

        recording_bar.setObjectName(
            "RecordingBar"
        )

        recording_layout = QHBoxLayout(
            recording_bar
        )

        recording_layout.setContentsMargins(
            8, 5, 8, 5
        )

        self.recording_button = QPushButton(
            "●  Record Mac CPU"
        )

        self.recording_button.setMinimumHeight(
            36
        )

        self.recording_button.setStyleSheet(
            """
            QPushButton {
                background-color: #059669;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 9px 18px;
                font-size: 13px;
                font-weight: 600;
            }

            QPushButton:hover {
                background-color: #047857;
            }
            """
        )

        self.recording_button.clicked.connect(
            self.open_recording
        )

        recording_layout.addWidget(
            self.recording_button
        )

        self.recording_status = QLabel(
            "Capture real application CPU workloads."
        )

        self.recording_status.setWordWrap(True)

        recording_layout.addWidget(
            self.recording_status,
            1,
        )

        self.layout().insertWidget(
            0,
            recording_bar,
        )


    def open_recording(self):

        self.pause()

        dialog = RecordingWindow(self)

        result = dialog.exec()

        if result == QDialog.DialogCode.Accepted:

            self.rows = list(
                dialog.result_rows
            )

            self.reset()

            self.tabs.setCurrentIndex(0)

            self.recording_status.setText(
                f"Imported {len(self.rows)} CPU bursts "
                f"from {dialog.sample_count} samples."
            )

        dialog.deleteLater()