from PySide6.QtCore import Qt, QTimer

from PySide6.QtGui import QColor

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QLineEdit,
    QSpinBox,
    QComboBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QHBoxLayout,
    QGraphicsScene,
    QGraphicsView,
    QAbstractItemView,
    QMessageBox
)

from scheduler.scheduler import Scheduler


# ==================================================
# DEFAULT EXAMPLE
# ==================================================

EXAMPLE = [

    ("P1", 0, 8, 2),

    ("P2", 1, 6, 2),

    ("P3", 3, 5, 1),

    ("P4", 4, 4, 1),

    ("P5", 2, 7, 3),

    ("P6", 5, 3, 3)

]


# ==================================================
# LABORATORY CPU
# ==================================================

class LabCPU(Scheduler):

    def __init__(self, rows, q1, q2):

        super().__init__()

        self.quantum = {
            1: q1,
            2: q2
        }

        self.jobs = {}

        self.arrivals = {}

        self.blocks = []

        self.fresh = True

        for name, at, burst, q in rows:

            self.arrivals.setdefault(
                at,
                []
            ).append(
                (name, q, burst)
            )

        for args in self.arrivals.pop(0, []):

            self.add(*args)

    def add(self, app, q, burst):

        job = super().add(
            app,
            q,
            burst
        )

        self.jobs[app] = job

        return job

    def dispatch(self):

        old = self.cpu

        super().dispatch()

        if self.cpu is not old and self.cpu:

            self.left = self.quantum.get(

                self.cpu.queue,

                self.cpu.remaining

            )

            self.fresh = True

    def tick(self):

        p = self.cpu

        if (

            self.fresh

            or not self.blocks

            or self.blocks[-1][0] is not p

        ):

            self.blocks.append([

                p,

                self.time,

                self.time

            ])

        self.fresh = False

        self.blocks[-1][2] += 1

        self.step(

            self.arrivals.pop(

                self.time + 1,

                []

            )

        )


# ==================================================
# MANUAL LABORATORY
# ==================================================

class Laboratory(QWidget):

    def __init__(self):

        super().__init__()

        self.timer = QTimer(self)

        self.timer.timeout.connect(
            self.advance
        )

        box = QVBoxLayout(self)

        box.setContentsMargins(
            14, 10, 14, 10
        )

        box.setSpacing(5)

        # Helper for interface rows

        def row(*items):

            line = QHBoxLayout()

            for item in items:

                if isinstance(item, tuple):

                    label, action = item

                    item = QPushButton(label)

                    item.clicked.connect(
                        action
                    )

                elif isinstance(item, str):

                    item = QLabel(item)

                line.addWidget(item)

            box.addLayout(line)

        # Number input

        def spin(low, value):

            field = QSpinBox()

            field.setRange(
                low,
                999
            )

            field.setValue(value)

            field.setMinimumWidth(58)

            return field

        # Process inputs

        self.pid = QLineEdit()

        self.pid.setMaxLength(6)

        self.pid.setPlaceholderText(
            "PID"
        )

        self.pid.setMaximumWidth(90)

        self.at = spin(0, 0)

        self.bt = spin(1, 5)

        self.queue = QComboBox()

        self.queue.addItems([
            "Q1", "Q2", "Q3"
        ])

        self.q1 = spin(1, 2)

        self.q2 = spin(1, 4)

        row(

            self.pid,

            "Arrival",

            self.at,

            "Burst",

            self.bt,

            self.queue,

            ("Add", self.add_row),

            ("Remove", self.remove)

        )

        row(

            "Q1 RR",

            self.q1,

            "Q2 RR",

            self.q2,

            "Q3 FCFS",

            ("Example", self.example),

            ("Clear", self.clear_rows)

        )

        # Table

        self.table = QTableWidget(0, 10)

        self.table.setHorizontalHeaderLabels([

            "PID",

            "Arrival",

            "Burst",

            "Queue",

            "State",

            "Left",

            "CT",

            "WT",

            "TAT",

            "RT"

        ])

        self.table.verticalHeader().hide()

        self.table.verticalHeader().setDefaultSectionSize(
            24
        )

        self.table.setSelectionBehavior(

            QAbstractItemView.SelectionBehavior.SelectRows

        )

        self.table.setEditTriggers(

            QAbstractItemView.EditTrigger.NoEditTriggers

        )

        widths = [

            78, 62, 57, 60, 92,

            50, 55, 55, 55, 55

        ]

        for i, width in enumerate(widths):

            self.table.setColumnWidth(
                i,
                width
            )

        box.addWidget(
            self.table,
            1
        )

        # Playback speed

        self.speed = QComboBox()

        self.speed.addItems([
            "1x", "2x", "4x", "8x"
        ])

        self.speed.currentIndexChanged.connect(
            self.set_speed
        )

        self.set_speed(0)

        # Playback controls

        row(

            ("Run", self.run),

            ("Pause", self.pause),

            ("Step", self.step_once),

            ("Finish", self.finish),

            ("Reset", self.reset),

            self.speed

        )

        self.status = QLabel()

        self.lines = QLabel()

        self.lines.setWordWrap(True)

        box.addWidget(self.status)

        box.addWidget(self.lines)

        # Gantt chart

        self.scene = QGraphicsScene(self)

        self.view = QGraphicsView(
            self.scene
        )

        self.view.setFixedHeight(86)

        self.view.setBackgroundBrush(
            QColor("#F1F5F9")
        )

        self.view.setAlignment(

            Qt.AlignmentFlag.AlignLeft

            | Qt.AlignmentFlag.AlignTop

        )

        box.addWidget(self.view)

        # Metrics

        self.metrics = QLabel()

        self.metrics.setWordWrap(True)

        box.addWidget(self.metrics)

        self.q1.valueChanged.connect(
            self.reset
        )

        self.q2.valueChanged.connect(
            self.reset
        )

        self.example()

    # ==========================================
    # SIMULATION SPEED
    # ==========================================

    def set_speed(self, index):

        self.timer.setInterval(

            1000 // (2 ** index)

        )

    # ==========================================
    # LOAD EXAMPLE
    # ==========================================

    def example(self):

        self.rows = EXAMPLE.copy()

        self.q1.setValue(2)

        self.q2.setValue(4)

        self.reset()

    def clear_rows(self):

        self.rows = []

        self.reset()

    # ==========================================
    # ADD PROCESS
    # ==========================================

    def add_row(self):

        name = self.pid.text().strip()

        if (

            not name.isalnum()

            or name.lower() == "idle"

            or any(

                r[0].lower() == name.lower()

                for r in self.rows

            )

        ):

            QMessageBox.warning(

                self,

                "Invalid PID",

                "Enter a unique process ID."

            )

            return

        if (

            sum(r[2] for r in self.rows)

            + self.bt.value() > 2000

        ):

            QMessageBox.warning(

                self,

                "Laboratory Size",

                "Keep total burst time at or below 2000."

            )

            return

        self.rows.append((

            name,

            self.at.value(),

            self.bt.value(),

            self.queue.currentIndex() + 1

        ))

        self.pid.clear()

        self.reset()

    # ==========================================
    # REMOVE PROCESS
    # ==========================================

    def remove(self):

        selected = {

            item.row()

            for item in self.table.selectedIndexes()

        }

        for index in sorted(
            selected,
            reverse=True
        ):

            self.rows.pop(index)

        self.reset()

    # ==========================================
    # RESET
    # ==========================================

    def reset(self):

        self.timer.stop()

        self.cpu = LabCPU(

            self.rows,

            self.q1.value(),

            self.q2.value()

        )

        self.table.setRowCount(
            len(self.rows)
        )

        self.scene.clear()

        self.refresh()

    # ==========================================
    # PLAYBACK
    # ==========================================

    def run(self):

        if self.rows:

            if self.cpu.done == len(self.rows):

                self.reset()

            self.timer.start()

            self.refresh()

    def pause(self):

        self.timer.stop()

        self.refresh()

    def advance(self):

        if self.cpu.done < len(self.rows):

            self.cpu.tick()

        if self.cpu.done == len(self.rows):

            self.timer.stop()

        self.refresh()

    def step_once(self):

        self.timer.stop()

        self.advance()

    def finish(self):

        self.timer.stop()

        while self.cpu.done < len(self.rows):

            self.cpu.tick()

        self.refresh()

    # ==========================================
    # REFRESH LABORATORY
    # ==========================================

    def refresh(self):

        s = self.cpu

        mode = (

            "Running"

            if self.timer.isActive()

            else "Paused"

        )

        if s.done == len(self.rows):

            mode = (

                "Complete"

                if self.rows

                else "Add a process"

            )

        current = (

            s.cpu.app

            if s.cpu

            else "Idle"

        )

        self.status.setText(

            f"{mode}    |    Time: {s.time}"

            f"    |    CPU: {current}"

            f"    |    Completed: "

            f"{s.done}/{len(self.rows)}"

        )

        # Ready queues

        queue_text = []

        for q, line in s.ready.items():

            names = " → ".join(

                p.app for p in line

            )

            queue_text.append(

                f"Q{q}: {names or 'Empty'}"

            )

        self.lines.setText(

            "    |    ".join(queue_text)

        )

        # Process table

        for i, row in enumerate(self.rows):

            name, at, burst, q = row

            p = s.jobs.get(name)

            if p is None:

                state = "Pending"

            elif p.end is not None:

                state = "Done"

            elif p is s.cpu:

                state = "Running"

            else:

                state = "Ready"

            ct = p.end if p else None

            tat = (

                ct - at

                if ct is not None

                else None

            )

            wt = (

                tat - burst

                if tat is not None

                else None

            )

            rt = (

                p.start - at

                if p and p.start is not None

                else None

            )

            values = [

                name,

                at,

                burst,

                f"Q{q}",

                state,

                p.remaining if p else burst,

                ct,

                wt,

                tat,

                rt

            ]

            for j, value in enumerate(values):

                cell = QTableWidgetItem(

                    "—"

                    if value is None

                    else str(value)

                )

                cell.setTextAlignment(

                    Qt.AlignmentFlag.AlignCenter

                )

                if j == 3:

                    colors = {

                        1: "#2563EB",

                        2: "#059669",

                        3: "#EA580C"

                    }

                    cell.setForeground(
                        QColor(colors[q])
                    )

                self.table.setItem(
                    i,
                    j,
                    cell
                )

        # Performance metrics

        if not s.done:

            self.metrics.setText(

                "Waiting for completed processes..."

            )

        else:

            self.metrics.setText(

                f"Avg WT: {s.wait / s.done:.2f}"

                f"    |    Avg TAT: {s.turn / s.done:.2f}"

                f"    |    Avg RT: {s.response / s.done:.2f}"

                f"    |    CPU: {s.cpu_utilization():.1f}%"

            )

        self.draw_chart()

    # ==========================================
    # GANTT CHART
    # ==========================================

    def draw_chart(self):

        colors = [

            "#64748B",

            "#2563EB",

            "#047857",

            "#C2410C"

        ]

        self.scene.clear()

        for p, start, end in self.cpu.blocks:

            x = 12 + start * 42

            width = (end - start) * 42 - 2

            color = QColor(

                colors[p.queue if p else 0]

            )

            bar = self.scene.addRect(

                x,

                3,

                width,

                31,

                color,

                color

            )

            name = p.app if p else "Idle"

            bar.setToolTip(
                f"{name}   {start}–{end}"
            )

            label = self.scene.addSimpleText(
                name
            )

            label.setBrush(
                QColor("white")
            )

            scale = min(

                1,

                (width - 4)

                / max(1, label.boundingRect().width())

            )

            label.setScale(scale)

            label.setPos(
                x + 3,
                10
            )

            time_label = self.scene.addSimpleText(
                str(start)
            )

            time_label.setBrush(
                QColor("#1E293B")
            )

            time_label.setPos(
                x - 5,
                38
            )

        end_x = 12 + self.cpu.time * 42

        final_label = self.scene.addSimpleText(
            str(self.cpu.time)
        )

        final_label.setBrush(
            QColor("#1E293B")
        )

        final_label.setPos(
            end_x - 5,
            38
        )

        self.scene.setSceneRect(

            0,

            0,

            end_x + 45,

            61

        )

        self.view.ensureVisible(

            end_x,

            0,

            10,

            55,

            10,

            0

        )