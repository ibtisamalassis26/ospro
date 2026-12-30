from PySide6.QtWidgets import (
    QWidget,
    QPushButton,
    QHBoxLayout,
    QVBoxLayout,
    QScrollArea
)

from PySide6.QtCore import Qt

from applications.base_laboratory import (

    Laboratory as BaseLaboratory,

    LabCPU,

    EXAMPLE

)

from components.scheduling_metrics import (
    SchedulingMetrics
)


# ==================================================
# STARVATION DEMONSTRATION DATA
# ==================================================

# Format:
# PID, Arrival, Burst, Queue

STARVATION_EXAMPLE = [

    ("P1", 0, 15, 1),

    ("P2", 1, 12, 1),

    ("P3", 2, 10, 1),

    ("P4", 0, 8, 2),

    ("P5", 0, 5, 3)

]


# ==================================================
# CONTEXT SWITCH DEMONSTRATION DATA
# ==================================================

CONTEXT_EXAMPLE = [

    ("P1", 0, 8, 1),

    ("P2", 0, 8, 1),

    ("P3", 0, 8, 1),

    ("P4", 0, 8, 1)

]


# ==================================================
# ENHANCED SCHEDULING LABORATORY
# ==================================================

class Laboratory(BaseLaboratory):

    def __init__(self):

        # Initialize original scheduling laboratory

        super().__init__()

        # ==========================================
        # EXPERIMENT BUTTONS
        # ==========================================

        experiment_layout = QHBoxLayout()

        experiment_layout.setSpacing(8)

        # Starvation demonstration

        self.starvation_button = QPushButton(

            "Starvation Demo"

        )

        self.starvation_button.setCursor(

            Qt.CursorShape.PointingHandCursor

        )

        self.starvation_button.clicked.connect(

            self.load_starvation_demo

        )

        self.starvation_button.setStyleSheet("""

            QPushButton {

                background-color: #EA580C;

                color: white;

                border: none;

                border-radius: 8px;

                padding: 8px 12px;

                font-size: 12px;

                font-weight: bold;

            }

            QPushButton:hover {

                background-color: #C2410C;

            }

        """)

        # Context switching demonstration

        self.context_button = QPushButton(

            "Context Switch Demo"

        )

        self.context_button.setCursor(

            Qt.CursorShape.PointingHandCursor

        )

        self.context_button.clicked.connect(

            self.load_context_demo

        )

        self.context_button.setStyleSheet("""

            QPushButton {

                background-color: #7C3AED;

                color: white;

                border: none;

                border-radius: 8px;

                padding: 8px 12px;

                font-size: 12px;

                font-weight: bold;

            }

            QPushButton:hover {

                background-color: #6D28D9;

            }

        """)

        experiment_layout.addWidget(

            self.starvation_button

        )

        experiment_layout.addWidget(

            self.context_button

        )

        # Insert experiments below input controls

        self.layout().insertLayout(

            2,

            experiment_layout

        )

        # ==========================================
        # ADD PERFORMANCE METRICS
        # ==========================================

        self.stats_panel = SchedulingMetrics()

        self.layout().addWidget(

            self.stats_panel

        )

        # Process table dimensions

        self.table.setMinimumHeight(
            105
        )

        self.table.verticalHeader().setDefaultSectionSize(
            23
        )

        # Enable scrolling

        self.make_scrollable()

        # Update display

        self.refresh()

    # ==============================================
    # SCROLLABLE LABORATORY
    # ==============================================

    def make_scrollable(self):

        original_layout = self.layout()

        self.content_area = QWidget()

        self.content_area.setLayout(

            original_layout

        )

        self.scroll_area = QScrollArea()

        self.scroll_area.setWidgetResizable(
            True
        )

        self.scroll_area.setWidget(

            self.content_area

        )

        self.scroll_area.setFrameShape(

            QScrollArea.Shape.NoFrame

        )

        self.scroll_area.setHorizontalScrollBarPolicy(

            Qt.ScrollBarPolicy.ScrollBarAsNeeded

        )

        self.scroll_area.setVerticalScrollBarPolicy(

            Qt.ScrollBarPolicy.ScrollBarAsNeeded

        )

        self.scroll_area.setStyleSheet("""

            QScrollArea {

                background-color: transparent;

                border: none;

            }

        """)

        self.scroll_area.viewport().setAutoFillBackground(
            False
        )

        self.content_area.setAutoFillBackground(
            False
        )

        outer_layout = QVBoxLayout(self)

        outer_layout.setContentsMargins(
            0, 0, 0, 0
        )

        outer_layout.addWidget(

            self.scroll_area

        )

    # ==============================================
    # LOAD STARVATION EXAMPLE
    # ==============================================

    def load_starvation_demo(self):

        self.timer.stop()

        self.rows = STARVATION_EXAMPLE.copy()

        self.q1.setValue(2)

        self.q2.setValue(4)

        self.reset()

    # ==============================================
    # LOAD CONTEXT SWITCH EXAMPLE
    # ==============================================

    def load_context_demo(self):

        self.timer.stop()

        self.rows = CONTEXT_EXAMPLE.copy()

        self.q1.setValue(2)

        self.q2.setValue(4)

        self.reset()

    # ==============================================
    # REFRESH LABORATORY
    # ==============================================

    def refresh(self):

        # Update the original laboratory

        super().refresh()

        # Update additional statistics

        if hasattr(self, "stats_panel"):

            self.stats_panel.show_stats(

                self.cpu

            )