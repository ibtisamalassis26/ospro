from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QComboBox,
    QTableWidget,
    QTableWidgetItem,
    QAbstractItemView
)

from PySide6.QtCore import Qt

from PySide6.QtGui import (
    QColor,
    QPainter,
    QFont
)


# ==================================================
# CPU TIMELINE
# ==================================================

class Timeline(QWidget):

    def __init__(self, controller):

        super().__init__()

        self.controller = controller

        self.setMinimumHeight(75)

        self.colors = {
            1: "#2563EB",
            2: "#059669",
            3: "#EA580C"
        }

    def paintEvent(self, event):

        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        scheduler = self.controller.scheduler

        history = list(
            scheduler.history
        )[-24:]

        text_color = (
            "#E2E8F0"
            if self.controller.dark_mode
            else "#334155"
        )

        if not history:

            painter.setPen(
                QColor(text_color)
            )

            painter.drawText(
                self.rect(),
                Qt.AlignmentFlag.AlignCenter,
                "Waiting for CPU activity..."
            )

            painter.end()

            return

        width = self.width() - 20

        unit = width / len(history)

        start_time = (
            scheduler.time - len(history)
        )

        segments = []

        index = 0

        while index < len(history):

            process = history[index]

            end = index + 1

            while (
                end < len(history)
                and history[end] is process
            ):

                end += 1

            segments.append(
                (process, index, end)
            )

            index = end

        painter.setFont(
            QFont("Helvetica Neue", 10)
        )

        last_label_x = -100

        for process, start, end in segments:

            x = int(
                10 + start * unit
            )

            block_width = int(
                (end - start) * unit
            )

            if process is None:

                color = "#94A3B8"

                label = "Idle"

            else:

                color = self.colors[
                    process.queue
                ]

                label = f"P{process.pid}"

            painter.setPen(
                Qt.PenStyle.NoPen
            )

            painter.setBrush(
                QColor(color)
            )

            painter.drawRoundedRect(
                x,
                7,
                max(1, block_width - 2),
                38,
                5,
                5
            )

            painter.setPen(
                QColor("white")
            )

            if block_width >= 26:

                painter.drawText(
                    x,
                    7,
                    block_width,
                    38,
                    Qt.AlignmentFlag.AlignCenter,
                    label
                )

            painter.setPen(
                QColor(text_color)
            )

            if (
                x - last_label_x > 28
                and x < self.width() - 40
            ):

                painter.drawText(
                    x,
                    62,
                    str(start_time + start)
                )

                last_label_x = x

        painter.drawText(
            self.width() - 35,
            62,
            str(scheduler.time)
        )

        painter.end()


# ==================================================
# ACTIVITY MONITOR
# ==================================================

class ActivityMonitor(QWidget):

    def __init__(self, controller):

        super().__init__()

        self.controller = controller

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            15, 10, 15, 10
        )

        layout.setSpacing(8)

        # Header

        header = QHBoxLayout()

        header.addWidget(
            QLabel("<b>CPU Activity Monitor</b>")
        )

        header.addStretch()

        self.status_label = QLabel()

        header.addWidget(
            self.status_label
        )

        layout.addLayout(header)

        # Playback controls

        controls = QHBoxLayout()

        actions = [

            ("Start", controller.start_cpu),

            ("Pause", controller.pause_cpu),

            ("Step", controller.step_cpu),

            ("Reset", controller.reset_cpu)

        ]

        for title, action in actions:

            button = QPushButton(title)

            button.clicked.connect(action)

            controls.addWidget(button)

        controls.addStretch()

        controls.addWidget(
            QLabel("Speed")
        )

        self.speed_box = QComboBox()

        self.speed_box.addItems(
            list(controller.speed_options)
        )

        self.speed_box.setCurrentText(
            controller.cpu_speed
        )

        self.speed_box.currentTextChanged.connect(
            controller.change_speed
        )

        controls.addWidget(
            self.speed_box
        )

        layout.addLayout(controls)

        # CPU information

        self.cpu_info = QLabel()

        self.cpu_info.setWordWrap(True)

        layout.addWidget(
            self.cpu_info
        )

        # Ready queues

        self.queue_labels = {}

        queue_config = [

            (1, "Q1 • System • RR (2)", "#2563EB"),

            (2, "Q2 • Interactive • RR (4)", "#059669"),

            (3, "Q3 • Background • FCFS", "#EA580C")

        ]

        for number, name, color in queue_config:

            row = QHBoxLayout()

            title = QLabel(name)

            title.setFixedWidth(205)

            title.setStyleSheet(f"""

                QLabel {{
                    background-color: {color};
                    color: white;
                    padding: 6px;
                    border-radius: 7px;
                    font-size: 11px;
                    font-weight: bold;
                }}

            """)

            row.addWidget(title)

            queue_label = QLabel("Empty")

            queue_label.setWordWrap(True)

            self.queue_labels[number] = (
                queue_label
            )

            row.addWidget(
                queue_label,
                1
            )

            layout.addLayout(row)

        # Process table

        self.table = QTableWidget(0, 7)

        self.table.setHorizontalHeaderLabels([

            "PID",

            "Application",

            "Queue",

            "Burst",

            "Left",

            "State",

            "Waiting"

        ])

        self.table.verticalHeader().hide()

        self.table.verticalHeader().setDefaultSectionSize(
            25
        )

        self.table.setEditTriggers(

            QAbstractItemView.EditTrigger.NoEditTriggers

        )

        widths = [
            55, 170, 65, 60, 55, 100, 80
        ]

        for i, width in enumerate(widths):

            self.table.setColumnWidth(
                i,
                width
            )

        self.table.setMinimumHeight(100)

        layout.addWidget(
            self.table,
            1
        )

        # Timeline

        layout.addWidget(

            QLabel(
                "<b>CPU Timeline • Latest 24 units</b>"
            )

        )

        self.timeline = Timeline(
            controller
        )

        layout.addWidget(
            self.timeline
        )

        # Performance metrics

        self.metrics = QLabel()

        self.metrics.setWordWrap(True)

        layout.addWidget(
            self.metrics
        )

        # Event message

        self.event_label = QLabel()

        self.event_label.setWordWrap(True)

        self.event_label.setStyleSheet("""

            QLabel {
                background-color: #E0E7FF;
                color: #3730A3;
                border-radius: 8px;
                padding: 7px;
                font-size: 12px;
            }

        """)

        layout.addWidget(
            self.event_label
        )

        self.refresh()

    # ==========================================
    # REFRESH ACTIVITY MONITOR
    # ==========================================

    def refresh(self):

        s = self.controller.scheduler

        if self.controller.cpu_timer.isActive():

            self.status_label.setText(
                "● RUNNING"
            )

            self.status_label.setStyleSheet(
                "color:#10B981;font-weight:bold;"
            )

        else:

            self.status_label.setText(
                "● PAUSED"
            )

            self.status_label.setStyleSheet(
                "color:#F59E0B;font-weight:bold;"
            )

        # CPU information

        if s.cpu is None:

            current = "Idle"

            quantum = "—"

        else:

            current = (
                f"P{s.cpu.pid} {s.cpu.app}"
            )

            if s.cpu.queue == 3:

                quantum = "FCFS"

            else:

                quantum = str(s.left)

        self.cpu_info.setText(

            f"<b>Time</b> {s.time}"

            f"   |   <b>CPU</b> {current}"

            f"   |   <b>Quantum</b> {quantum}"

            f"   |   <b>Utilization</b> "

            f"{s.cpu_utilization():.1f}%"

        )

        # Ready queues

        for q in (1, 2, 3):

            queue = s.ready[q]

            if not queue:

                text = "Empty"

            else:

                text = " → ".join(

                    f"P{p.pid} ({p.remaining})"

                    for p in list(queue)[:5]

                )

                if len(queue) > 5:

                    text += (
                        f" +{len(queue) - 5} more"
                    )

            self.queue_labels[q].setText(
                text
            )

        # Process table

        processes = (

            s.active_jobs()

            + list(s.finished)

        )

        self.table.setRowCount(
            len(processes)
        )

        for row, p in enumerate(processes):

            state = s.get_state(p)

            end = (

                s.time

                if p.end is None

                else p.end

            )

            waiting = (

                end

                - p.arrival

                - p.burst

                + p.remaining

            )

            values = [

                f"P{p.pid}",

                p.app,

                f"Q{p.queue}",

                p.burst,

                p.remaining,

                state,

                waiting

            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(
                    str(value)
                )

                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )

                if state == "Running":

                    item.setForeground(
                        QColor("#10B981")
                    )

                elif state == "Completed":

                    item.setForeground(
                        QColor("#8492A6")
                    )

                self.table.setItem(
                    row,
                    column,
                    item
                )

        # Performance metrics

        self.metrics.setText(

            f"<b>Avg WT</b> "

            f"{s.average_waiting():.2f}"

            f"    |    <b>Avg TAT</b> "

            f"{s.average_turnaround():.2f}"

            f"    |    <b>Avg RT</b> "

            f"{s.average_response():.2f}"

            f"    |    <b>Completed</b> "

            f"{s.done}"

        )

        self.event_label.setText(
            s.event
        )

        self.timeline.update()