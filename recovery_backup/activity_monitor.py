from PySide6.QtWidgets import (
    QScrollArea,
    QWidget,
    QVBoxLayout
)

from PySide6.QtCore import Qt

from components.base_activity_monitor import (

    ActivityMonitor as BaseActivityMonitor,

    Timeline

)

from components.scheduling_metrics import (
    SchedulingMetrics
)


# ==================================================
# ENHANCED ACTIVITY MONITOR
# ==================================================

class ActivityMonitor(BaseActivityMonitor):

    def __init__(self, controller):

        # Load original Activity Monitor

        super().__init__(controller)

        # Add enhanced scheduling metrics

        self.stats_panel = SchedulingMetrics()

        self.layout().addWidget(

            self.stats_panel

        )

        # Adjust process table height

        self.table.setMinimumHeight(
            85
        )

        self.table.verticalHeader().setDefaultSectionSize(
            23
        )

        # Create scrollable content

        self.make_scrollable()

        # Display initial statistics

        self.refresh()

    # ==============================================
    # SCROLLABLE WINDOW CONTENT
    # ==============================================

    def make_scrollable(self):

        original_layout = self.layout()

        # Move existing layout into a container

        self.content_area = QWidget()

        self.content_area.setLayout(

            original_layout

        )

        # Create scroll area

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

        # New outer layout

        outer_layout = QVBoxLayout(self)

        outer_layout.setContentsMargins(
            0, 0, 0, 0
        )

        outer_layout.addWidget(

            self.scroll_area

        )

    # ==============================================
    # REFRESH MONITOR
    # ==============================================

    def refresh(self):

        # Refresh original monitor data

        super().refresh()

        # During initial creation, the new
        # metrics panel may not exist yet

        if not hasattr(self, "stats_panel"):

            return

        scheduler = self.controller.scheduler

        # Update performance statistics

        self.stats_panel.show_stats(

            scheduler

        )