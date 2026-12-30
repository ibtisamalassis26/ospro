from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QScrollArea,
    QTabWidget,
    QPushButton,
    QLabel,
    QComboBox,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView
)

from PySide6.QtCore import Qt

from PySide6.QtGui import QColor

from applications.base_laboratory import (
    Laboratory as BaseLaboratory,
    LabCPU,
    EXAMPLE
)

from components.scheduling_metrics import (
    SchedulingMetrics
)


# ==================================================
# STARVATION DEMONSTRATION
# ==================================================

STARVATION_EXAMPLE = [

    ("P1", 0, 15, 1),

    ("P2", 1, 12, 1),

    ("P3", 2, 10, 1),

    ("P4", 0, 8, 2),

    ("P5", 0, 5, 3)

]


# ==================================================
# CONTEXT SWITCH DEMONSTRATION
# ==================================================

CONTEXT_EXAMPLE = [

    ("P1", 0, 8, 1),

    ("P2", 0, 8, 1),

    ("P3", 0, 8, 1),

    ("P4", 0, 8, 1)

]


# ==================================================
# WEIGHTED MULTILEVEL QUEUE CPU
# ==================================================

class WeightedCPU(LabCPU):

    def __init__(self, rows, q1, q2, budgets):

        # Queue allocations

        self.budgets = tuple(budgets)

        if (
            len(self.budgets) != 3
            or any(value < 1 for value in self.budgets)
        ):

            raise ValueError(
                "Each queue requires a positive allocation."
            )

        # Start with Q1

        self.q = 1

        # Remaining CPU allocation for current queue

        self.credit = self.budgets[0]

        # Store unused Round Robin quantum

        self.saved = {}

        # Delay dispatch until arrivals are collected

        self.collecting = True

        # Initialize original laboratory scheduler

        super().__init__(
            rows,
            q1,
            q2
        )

        self.collecting = False

        # Select first process

        self.dispatch()

    # ==============================================
    # EXECUTE ONE WEIGHTED CPU TIME UNIT
    # ==============================================

    def tick(self):

        # Consume one queue allocation unit
        # only when the CPU is executing a process

        if self.cpu is not None:

            self.credit -= 1

        # Allow original scheduler to handle:
        # - CPU execution
        # - new process arrivals
        # - process completion
        # - Round Robin expiration
        # - starvation detection
        # - context switch counting

        self.collecting = True

        super().tick()

        self.collecting = False

        # Select the next process using
        # weighted queue rotation

        self.dispatch()

    # ==============================================
    # WEIGHTED DISPATCHER
    # ==============================================

    def dispatch(self):

        # Wait until all arrivals have been added

        if self.collecting:

            return

        # ==========================================
        # CHECK CURRENT PROCESS
        # ==========================================

        if self.cpu is not None:

            # Current queue still has CPU allocation

            if self.credit > 0:

                return

            # Queue allocation expired
            # Preserve unused process quantum

            self.saved[self.cpu.pid] = self.left

            # Return interrupted process
            # to the front of its original queue

            self.ready[self.q].appendleft(
                self.cpu
            )

            self.cpu = None

        # ==========================================
        # CHECK FOR IDLE CPU
        # ==========================================

        if not any(self.ready.values()):

            self.q = 1

            self.credit = self.budgets[0]

            self.left = 0

            return

        # ==========================================
        # ROTATE BETWEEN QUEUES
        # ==========================================

        while (

            self.credit == 0

            or not self.ready[self.q]

        ):

            # Q1 → Q2 → Q3 → Q1

            self.q = self.q % 3 + 1

            # Assign new CPU allocation

            self.credit = self.budgets[
                self.q - 1
            ]

        # ==========================================
        # SELECT NEXT PROCESS
        # ==========================================

        self.cpu = self.ready[
            self.q
        ].popleft()

        # Round Robin quantum or FCFS remaining work

        quantum = self.quantum.get(

            self.q,

            self.cpu.remaining

        )

        # Restore interrupted process quantum

        self.left = self.saved.pop(

            self.cpu.pid,

            quantum

        )

        # Begin a new Gantt chart execution block

        self.fresh = True


# ==================================================
# ENHANCED SCHEDULING LABORATORY
# ==================================================

class Laboratory(BaseLaboratory):

    def __init__(self):

        # Load previous laboratory

        super().__init__()

        # Move original interface into a
        # scrollable simulation page

        body = QWidget()

        body.setLayout(
            self.layout()
        )

        form = body.layout()

        # ==========================================
        # POLICY SELECTION
        # ==========================================

        self.policy = QComboBox()

        self.policy.addItems([

            "Fixed Priority",

            "Weighted Time Slicing"

        ])

        self.policy.setMinimumWidth(
            180
        )

        # ==========================================
        # QUEUE ALLOCATION INPUTS
        # ==========================================

        self.weights = []

        policy_layout = QHBoxLayout()

        policy_layout.setSpacing(7)

        policy_layout.addWidget(
            self.policy
        )

        policy_layout.addWidget(
            QLabel("Allocation")
        )

        queue_defaults = [

            12,

            6,

            2

        ]

        for q, value in enumerate(
            queue_defaults,
            1
        ):

            policy_layout.addWidget(

                QLabel(f"Q{q}")

            )

            field = QSpinBox()

            field.setRange(
                1,
                100
            )

            field.setValue(value)

            field.setMinimumWidth(58)

            field.setToolTip(

                "CPU time units allocated "
                "to this queue per visit"

            )

            field.setStyleSheet("""

                QSpinBox {

                    border: 1px solid #94A3B8;

                    border-radius: 7px;

                    padding: 5px;

                    min-height: 20px;

                }

                QSpinBox:focus {

                    border: 1px solid #8B5CF6;

                }

            """)

            policy_layout.addWidget(field)

            self.weights.append(field)

        form.insertLayout(
            0,
            policy_layout
        )

        # ==========================================
        # EXPERIMENT BUTTONS
        # ==========================================

        demos = QHBoxLayout()

        demos.setSpacing(8)

        self.starvation_button = QPushButton(

            "Starvation Demo"

        )

        self.context_button = QPushButton(

            "Context Switch Demo"

        )

        self.compare_button = QPushButton(

            "Compare Both"

        )

        self.starvation_button.clicked.connect(

            self.load_starvation_demo

        )

        self.context_button.clicked.connect(

            self.load_context_demo

        )

        self.compare_button.clicked.connect(

            self.compare

        )

        # Button colors

        buttons = [

            (
                self.starvation_button,
                "#EA580C",
                "#C2410C"
            ),

            (
                self.context_button,
                "#7C3AED",
                "#6D28D9"
            ),

            (
                self.compare_button,
                "#059669",
                "#047857"
            )

        ]

        for button, color, hover in buttons:

            button.setCursor(

                Qt.CursorShape.PointingHandCursor

            )

            button.setStyleSheet(f"""

                QPushButton {{

                    background-color: {color};

                    color: white;

                    border: none;

                    border-radius: 8px;

                    padding: 8px 12px;

                    font-size: 12px;

                    font-weight: bold;

                }}

                QPushButton:hover {{

                    background-color: {hover};

                }}

            """)

            demos.addWidget(button)

        form.insertLayout(
            3,
            demos
        )

        # ==========================================
        # EXISTING SCHEDULING METRICS
        # ==========================================

        self.stats_panel = SchedulingMetrics()

        form.addWidget(
            self.stats_panel
        )

        # ==========================================
        # POLICY INFORMATION
        # ==========================================

        self.note = QLabel()

        self.note.setWordWrap(True)

        self.note.setStyleSheet("""

            QLabel {

                background-color: #E0E7FF;

                color: #3730A3;

                border-radius: 8px;

                padding: 7px;

                font-size: 12px;

            }

        """)

        form.addWidget(
            self.note
        )

        # ==========================================
        # SCROLLABLE SIMULATION PAGE
        # ==========================================

        scroll = QScrollArea()

        scroll.setWidgetResizable(True)

        scroll.setWidget(body)

        scroll.setFrameShape(
            QScrollArea.Shape.NoFrame
        )

        scroll.setStyleSheet("""

            QScrollArea {

                background: transparent;

                border: none;

            }

        """)

        scroll.viewport().setAutoFillBackground(
            False
        )

        body.setAutoFillBackground(False)

        # ==========================================
        # TABS
        # ==========================================

        self.tabs = QTabWidget()

        self.tabs.addTab(

            scroll,

            "Simulation"

        )

        outer = QVBoxLayout(self)

        outer.setContentsMargins(
            5, 5, 5, 5
        )

        outer.addWidget(
            self.tabs
        )

        # ==========================================
        # COMPARISON PAGE
        # ==========================================

        page = QWidget()

        results = QVBoxLayout(page)

        results.setContentsMargins(
            12, 10, 12, 10
        )

        results.setSpacing(8)

        self.title = QLabel()

        self.title.setWordWrap(True)

        results.addWidget(
            self.title
        )

        # Main performance comparison

        self.summary = self.create_table([

            "Performance Metric",

            "Fixed Priority",

            "Weighted Slicing"

        ])

        results.addWidget(

            self.summary,

            2

        )

        # Individual process comparison

        results.addWidget(

            QLabel(
                "<b>Individual Process Comparison</b>"
            )

        )

        self.details = self.create_table([

            "PID",

            "Queue",

            "Fixed RT",

            "Weighted RT",

            "Fixed WT",

            "Weighted WT"

        ])

        results.addWidget(

            self.details,

            1

        )

        # Comparison interpretation

        self.analysis_label = QLabel()

        self.analysis_label.setWordWrap(True)

        self.analysis_label.setStyleSheet("""

            QLabel {

                background-color: #E0E7FF;

                color: #3730A3;

                border-radius: 8px;

                padding: 8px;

                font-size: 12px;

            }

        """)

        results.addWidget(
            self.analysis_label
        )

        # Add comparison tab

        self.tabs.addTab(

            page,

            "Comparison"

        )

        # ==========================================
        # CONNECT POLICY CHANGES
        # ==========================================

        self.policy.currentIndexChanged.connect(

            self.reset

        )

        for field in self.weights:

            field.valueChanged.connect(

                self.reset

            )

        # Initialize simulation

        self.reset()

    # ==============================================
    # CREATE A COMPARISON TABLE
    # ==============================================

    def create_table(self, headers):

        table = QTableWidget(

            0,

            len(headers)

        )

        table.setHorizontalHeaderLabels(

            headers

        )

        table.horizontalHeader().setSectionResizeMode(

            QHeaderView.ResizeMode.Stretch

        )

        table.verticalHeader().hide()

        table.verticalHeader().setDefaultSectionSize(

            26

        )

        table.setEditTriggers(

            QAbstractItemView.EditTrigger.NoEditTriggers

        )

        table.setSelectionBehavior(

            QAbstractItemView.SelectionBehavior.SelectRows

        )

        table.setMinimumHeight(100)

        return table

    # ==============================================
    # FILL TABLE
    # ==============================================

    def fill_table(self, table, rows):

        table.setRowCount(
            len(rows)
        )

        for i, row in enumerate(rows):

            for j, value in enumerate(row):

                item = QTableWidgetItem(

                    str(value)

                )

                item.setTextAlignment(

                    Qt.AlignmentFlag.AlignCenter

                )

                table.setItem(

                    i,

                    j,

                    item

                )

    # ==============================================
    # GET QUEUE ALLOCATIONS
    # ==============================================

    def budgets(self):

        return tuple(

            field.value()

            for field in self.weights

        )

    # ==============================================
    # CREATE SELECTED SCHEDULER
    # ==============================================

    def make_cpu(self, weighted):

        args = (

            self.rows,

            self.q1.value(),

            self.q2.value()

        )

        if weighted:

            return WeightedCPU(

                *args,

                self.budgets()

            )

        return LabCPU(*args)

    # ==============================================
    # RESET SIMULATION
    # ==============================================

    def reset(self):

        # The original laboratory constructor
        # calls reset before tabs exist.

        if not hasattr(self, "tabs"):

            return super().reset()

        self.timer.stop()

        weighted = (

            self.policy.currentIndex() == 1

        )

        self.cpu = self.make_cpu(

            weighted

        )

        self.table.setRowCount(

            len(self.rows)

        )

        self.scene.clear()

        # Old comparison results become invalid
        # when process data or parameters change.

        self.tabs.setCurrentIndex(0)

        self.tabs.setTabEnabled(

            1,

            False

        )

        self.refresh()

    # ==============================================
    # REFRESH SIMULATION
    # ==============================================

    def refresh(self):

        # Refresh existing laboratory contents

        super().refresh()

        if not hasattr(self, "tabs"):

            return

        # Context switch and starvation statistics

        self.stats_panel.show_stats(

            self.cpu

        )

        # Calculate queue percentages

        budgets = self.budgets()

        total = sum(budgets)

        percentages = [

            value / total * 100

            for value in budgets

        ]

        # Weighted scheduling information

        if isinstance(
            self.cpu,
            WeightedCPU
        ):

            if self.cpu.cpu is not None:

                current = (

                    f"Serving Q{self.cpu.q} • "

                    f"{self.cpu.credit} allocation "

                    f"units remaining"

                )

            else:

                current = "CPU idle"

            self.note.setText(

                f"<b>Weighted Time Slicing</b> • "

                f"Q1 {percentages[0]:.1f}% • "

                f"Q2 {percentages[1]:.1f}% • "

                f"Q3 {percentages[2]:.1f}%"

                f"<br>{current}"

            )

        else:

            self.note.setText(

                "<b>Fixed Priority</b> • "

                "Q1 → Q2 → Q3"

                "<br>Higher-priority queues "

                "interrupt lower-priority queues."

            )

    # ==============================================
    # LOAD STARVATION DEMONSTRATION
    # ==============================================

    def load_starvation_demo(self):

        self.timer.stop()

        self.rows = STARVATION_EXAMPLE.copy()

        self.defaults()

    # ==============================================
    # LOAD CONTEXT SWITCH DEMONSTRATION
    # ==============================================

    def load_context_demo(self):

        self.timer.stop()

        self.rows = CONTEXT_EXAMPLE.copy()

        self.defaults()

    # ==============================================
    # RESTORE DEFAULT PARAMETERS
    # ==============================================

    def defaults(self):

        self.q1.setValue(2)

        self.q2.setValue(4)

        for field, value in zip(

            self.weights,

            (12, 6, 2)

        ):

            field.setValue(value)

        self.reset()

    # ==============================================
    # CALCULATE PERFORMANCE VALUES
    # ==============================================

    def performance_values(self, scheduler):

        return [

            f"{scheduler.average_waiting():.2f}",

            f"{scheduler.average_turnaround():.2f}",

            f"{scheduler.average_response():.2f}",

            scheduler.peak,

            scheduler.alerts,

            scheduler.switches,

            scheduler.time,

            f"{scheduler.cpu_utilization():.1f}%"

        ]

    # ==============================================
    # COMPARE BOTH SCHEDULING POLICIES
    # ==============================================

    def compare(self):

        # Pause existing playback

        self.pause()

        if not self.rows:

            self.note.setText(

                "Add a process or load an example first."

            )

            return

        # Create two independent schedulers
        # using identical process inputs

        fixed = self.make_cpu(False)

        weighted = self.make_cpu(True)

        # ==========================================
        # RUN FIXED PRIORITY
        # ==========================================

        while fixed.done < len(self.rows):

            fixed.tick()

        # ==========================================
        # RUN WEIGHTED TIME SLICING
        # ==========================================

        while weighted.done < len(self.rows):

            weighted.tick()

        # Preserve comparison results

        self.fixed_result = fixed

        self.weighted_result = weighted

        # ==========================================
        # PERFORMANCE COMPARISON
        # ==========================================

        names = [

            "Average Waiting Time",

            "Average Turnaround Time",

            "Average Response Time",

            "Longest Continuous Wait",

            "Starvation Alerts",

            "Context Switches",

            "Total Execution Time",

            "CPU Utilization"

        ]

        fixed_values = self.performance_values(

            fixed

        )

        weighted_values = self.performance_values(

            weighted

        )

        comparison_rows = list(

            zip(

                names,

                fixed_values,

                weighted_values

            )

        )

        self.fill_table(

            self.summary,

            comparison_rows

        )

        # Highlight lower values for waiting,
        # turnaround, response, longest wait
        # and starvation alerts.

        for row in range(5):

            fixed_value = float(

                fixed_values[row]

            )

            weighted_value = float(

                weighted_values[row]

            )

            if fixed_value < weighted_value:

                self.summary.item(

                    row,

                    1

                ).setForeground(

                    QColor("#059669")

                )

            elif weighted_value < fixed_value:

                self.summary.item(

                    row,

                    2

                ).setForeground(

                    QColor("#059669")

                )

        # ==========================================
        # INDIVIDUAL PROCESS RESULTS
        # ==========================================

        process_rows = []

        for name, at, burst, q in self.rows:

            p_fixed = fixed.jobs[name]

            p_weighted = weighted.jobs[name]

            fixed_rt = (

                p_fixed.start - at

            )

            weighted_rt = (

                p_weighted.start - at

            )

            fixed_wt = (

                p_fixed.end - at - burst

            )

            weighted_wt = (

                p_weighted.end - at - burst

            )

            process_rows.append([

                name,

                f"Q{q}",

                fixed_rt,

                weighted_rt,

                fixed_wt,

                weighted_wt

            ])

        self.fill_table(

            self.details,

            process_rows

        )

        # ==========================================
        # DISPLAY EXPERIMENT CONFIGURATION
        # ==========================================

        budgets = self.budgets()

        total = sum(budgets)

        self.title.setText(

            "<b>Scheduling Policy Comparison</b>"

            f"<br>RR Quantums: "

            f"Q1 = {self.q1.value()}, "

            f"Q2 = {self.q2.value()}"

            f"   |   Allocations: "

            f"{budgets[0]} / "

            f"{budgets[1]} / "

            f"{budgets[2]}"

            f"   |   Cycle: {total} units"

            f"   |   Alert threshold: {fixed.LIMIT}"

        )

        # ==========================================
        # AUTOMATIC RESULT INTERPRETATION
        # ==========================================

        wait_change = (

            weighted.average_waiting()

            - fixed.average_waiting()

        )

        response_change = (

            weighted.average_response()

            - fixed.average_response()

        )

        switch_change = (

            weighted.switches

            - fixed.switches

        )

        alert_change = (

            weighted.alerts

            - fixed.alerts

        )

        self.analysis_label.setText(

            "<b>Weighted policy changes compared "

            "with fixed priority</b>"

            f"<br>Average waiting: {wait_change:+.2f}"

            f"    |    Response: {response_change:+.2f}"

            f"    |    Switches: {switch_change:+d}"

            f"    |    Alerts: {alert_change:+d}"

        )

        # Open comparison tab

        self.tabs.setTabEnabled(

            1,

            True

        )

        self.tabs.setCurrentIndex(1)