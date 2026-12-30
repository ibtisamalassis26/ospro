from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QComboBox,
    QPushButton,
    QProgressBar
)

from PySide6.QtCore import Qt


# ==================================================
# BACKGROUND APPLICATION PROFILES
# ==================================================

# Each application contains:
#
# 1. Start button text
# 2. Progress description
# 3. Measurement unit
# 4. Available workload options
#
# Each workload option contains:
# (Name, Simulated size, CPU burst time)


PROFILES = {

    "Antivirus": (

        "Start Scan",

        "Scanned",

        "items",

        [

            ("Quick Scan", 120, 10),

            ("Full System Scan", 900, 30)

        ]

    ),

    "System Update": (

        "Install Update",

        "Installed",

        "packages",

        [

            ("Security Patch", 12, 12),

            ("Pulsors 1.1 Update", 80, 40)

        ]

    ),

    "Cloud Backup": (

        "Start Backup",

        "Backed up",

        "files",

        [

            ("Documents", 60, 10),

            ("All Folders", 300, 25)

        ]

    ),

    "Files": (

        "Copy File",

        "Copied",

        "MB",

        [

            ("Notes.pdf", 6, 3),

            ("Project.zip", 100, 8),

            ("Photos.zip", 240, 12),

            ("Video.mov", 900, 30)

        ]

    )

}


# ==================================================
# APPLICATION APPEARANCE
# ==================================================

APP_INFO = {

    "Antivirus": {

        "icon": "🛡️",

        "title": "Pulsors Security",

        "description": (
            "Select a simulated security scan."
        ),

        "color": "#10B981"

    },

    "System Update": {

        "icon": "🔄",

        "title": "Software Update",

        "description": (
            "Choose a simulated Pulsors update."
        ),

        "color": "#3B82F6"

    },

    "Cloud Backup": {

        "icon": "☁️",

        "title": "Pulsors Cloud",

        "description": (
            "Select virtual folders to back up."
        ),

        "color": "#8B5CF6"

    },

    "Files": {

        "icon": "📁",

        "title": "File Manager",

        "description": (
            "Select a virtual file to copy."
        ),

        "color": "#F59E0B"

    }

}


# ==================================================
# BACKGROUND APPLICATION
# ==================================================

class BackgroundApp(QWidget):

    def __init__(self, controller, name):

        super().__init__()

        # Reference to Pulsors

        self.host = controller

        # Application name

        self.name = name

        # Current CPU task

        self.job = None

        # Cancellation state

        self.cancelled = False

        # Load application configuration

        self.info = APP_INFO[name]

        (
            self.action,
            self.verb,
            self.unit,
            self.options

        ) = PROFILES[name]

        self.create_interface()

        self.refresh()

    # ==============================================
    # CREATE APPLICATION INTERFACE
    # ==============================================

    def create_interface(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            22, 15, 22, 15
        )

        layout.setSpacing(10)

        # ==========================================
        # APPLICATION HEADER
        # ==========================================

        header = QHBoxLayout()

        icon = QLabel(

            f"<span style='font-size:34px;'>"

            f"{self.info['icon']}"

            f"</span>"

        )

        icon.setFixedWidth(55)

        header.addWidget(icon)

        title_layout = QVBoxLayout()

        title_layout.setSpacing(3)

        title = QLabel(

            f"<b>{self.info['title']}</b>"

        )

        description = QLabel(

            self.info["description"]

        )

        description.setWordWrap(True)

        title_layout.addWidget(title)

        title_layout.addWidget(description)

        header.addLayout(
            title_layout,
            1
        )

        layout.addLayout(header)

        # ==========================================
        # WORKLOAD SELECTION
        # ==========================================

        self.choice = QComboBox()

        for title, size, burst in self.options:

            self.choice.addItem(

                f"{title}  •  "

                f"{size} {self.unit}  •  "

                f"{burst} CPU units"

            )

        self.choice.setMinimumHeight(34)

        self.choice.currentIndexChanged.connect(
            self.reset
        )

        layout.addWidget(self.choice)

        # ==========================================
        # SCHEDULING INFORMATION
        # ==========================================

        scheduler_label = QLabel(

            "<b>Q3</b>  •  Background Queue  •  FCFS"

        )

        scheduler_label.setStyleSheet("""

            QLabel {

                background-color: #FFF7ED;

                color: #C2410C;

                border-radius: 8px;

                padding: 7px;

                font-size: 12px;

            }

        """)

        layout.addWidget(
            scheduler_label
        )

        # ==========================================
        # CURRENT PROCESS STATUS
        # ==========================================

        self.status = QLabel()

        self.status.setWordWrap(True)

        layout.addWidget(self.status)

        # ==========================================
        # PROGRESS BAR
        # ==========================================

        self.bar = QProgressBar()

        self.bar.setTextVisible(False)

        self.bar.setFixedHeight(13)

        color = self.info["color"]

        self.bar.setStyleSheet(f"""

            QProgressBar {{

                background-color: rgba(148, 163, 184, 60);

                border: none;

                border-radius: 6px;

            }}

            QProgressBar::chunk {{

                background-color: {color};

                border-radius: 6px;

            }}

        """)

        layout.addWidget(self.bar)

        # ==========================================
        # PROGRESS INFORMATION
        # ==========================================

        self.details = QLabel()

        self.details.setWordWrap(True)

        layout.addWidget(self.details)

        self.cpu_details = QLabel()

        self.cpu_details.setWordWrap(True)

        layout.addWidget(self.cpu_details)

        # ==========================================
        # APPLICATION BUTTONS
        # ==========================================

        buttons = QHBoxLayout()

        self.go = QPushButton(
            self.action
        )

        self.stop = QPushButton(
            "Cancel"
        )

        self.go.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.stop.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.go.clicked.connect(
            self.start
        )

        self.stop.clicked.connect(
            self.cancel
        )

        self.stop.setStyleSheet("""

            QPushButton {

                background-color: #EF4444;

                color: white;

                border: none;

                border-radius: 9px;

                padding: 10px 16px;

            }

            QPushButton:hover {

                background-color: #DC2626;

            }

            QPushButton:disabled {

                background-color: #CBD5E1;

                color: #64748B;

            }

        """)

        buttons.addWidget(self.go)

        buttons.addWidget(self.stop)

        layout.addLayout(buttons)

        # ==========================================
        # SIMULATION NOTICE
        # ==========================================

        notice = QLabel(

            "Educational simulation • No real files are accessed"

        )

        notice.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        notice.setStyleSheet("""

            QLabel {

                color: #8492A6;

                font-size: 10px;

                background: transparent;

            }

        """)

        layout.addWidget(notice)

    # ==============================================
    # CHECK WHETHER TASK IS ACTIVE
    # ==============================================

    def active(self):

        return (

            self.job is not None

            and self.job.end is None

            and not self.cancelled

        )

    # ==============================================
    # RESET APPLICATION
    # ==============================================

    def reset(self):

        self.job = None

        self.cancelled = False

        self.refresh()

    # ==============================================
    # START BACKGROUND PROCESS
    # ==============================================

    def start(self):

        if self.active():

            return

        # Get selected workload

        index = self.choice.currentIndex()

        title, size, burst = self.options[index]

        # Access desktop CPU scheduler

        scheduler = self.host.scheduler

        self.cancelled = False

        # Create Q3 background task

        self.job = scheduler.add(

            self.name,

            3,

            burst

        )

        scheduler.event = (

            f"{self.name}: {title} submitted "

            f"to Q3 as P{self.job.pid}."

        )

        # Refresh all monitoring information

        self.host.refresh_monitor()

    # ==============================================
    # CANCEL BACKGROUND PROCESS
    # ==============================================

    def cancel(self):

        if not self.active():

            return

        # Remove process from CPU and ready queues

        self.host.scheduler.cancel(
            self.name
        )

        self.cancelled = True

        self.host.scheduler.event = (

            f"{self.name} cancelled."

        )

        self.host.refresh_monitor()

    # ==============================================
    # UPDATE APPLICATION STATUS
    # ==============================================

    def refresh(self):

        scheduler = self.host.scheduler

        process = self.job

        # Selected workload information

        index = self.choice.currentIndex()

        title, size, burst = self.options[index]

        # Calculate CPU execution

        if process is not None:

            used = (

                burst - process.remaining

            )

        else:

            used = 0

        # Calculate percentage

        percentage = int(

            (used / burst) * 100

        )

        # Calculate simulated progress

        processed = (

            size * used // burst

        )

        # ==========================================
        # BUTTON STATES
        # ==========================================

        self.choice.setEnabled(
            not self.active()
        )

        self.go.setEnabled(
            not self.active()
        )

        self.stop.setEnabled(
            self.active()
        )

        # ==========================================
        # UPDATE PROGRESS BAR
        # ==========================================

        self.bar.setRange(
            0,
            burst
        )

        self.bar.setValue(
            used
        )

        self.details.setText(

            f"<b>{percentage}%</b>  •  "

            f"{self.verb} "

            f"{processed} / {size} {self.unit}"

        )

        self.cpu_details.setText(

            f"CPU used: {used} / {burst}"

            f"    |    Remaining: {burst - used}"

        )

        # ==========================================
        # NO TASK CREATED YET
        # ==========================================

        if process is None:

            self.status.setText(

                "Ready to start"

            )

            self.go.setText(
                self.action
            )

            return

        # ==========================================
        # TASK CANCELLED
        # ==========================================

        if self.cancelled:

            self.status.setText(

                f"P{process.pid}  •  "

                f"<span style='color:#EF4444;'>"

                f"Cancelled</span>"

            )

            self.go.setText(
                "Restart"
            )

            return

        # ==========================================
        # TASK COMPLETED
        # ==========================================

        if process.end is not None:

            waiting = (

                process.end

                - process.arrival

                - process.burst

            )

            self.status.setText(

                f"P{process.pid}  •  "

                f"<span style='color:#10B981;'>"

                f"<b>Completed</b></span>"

                f"  •  Time: {process.end}"

            )

            self.cpu_details.setText(

                f"CPU used: {burst} units"

                f"    |    Waiting: {waiting} units"

            )

            self.go.setText(
                "Run Again"
            )

            return

        # ==========================================
        # SIMULATION PAUSED
        # ==========================================

        if not self.host.cpu_timer.isActive():

            self.status.setText(

                f"P{process.pid}  •  "

                f"<span style='color:#8B5CF6;'>"

                f"Simulation paused</span>"

            )

            return

        # ==========================================
        # PROCESS RUNNING
        # ==========================================

        if scheduler.cpu is process:

            self.status.setText(

                f"P{process.pid}  •  "

                f"<span style='color:#10B981;'>"

                f"<b>Running on CPU</b></span>"

            )

        # ==========================================
        # PROCESS WAITING
        # ==========================================

        else:

            if scheduler.cpu is not None:

                running_name = scheduler.cpu.app

            else:

                running_name = "CPU"

            self.status.setText(

                f"P{process.pid}  •  "

                f"<span style='color:#F59E0B;'>"

                f"Waiting for CPU</span>"

                f"  •  {running_name} executing"

            )