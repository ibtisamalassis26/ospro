from pathlib import Path

from PySide6.QtCore import (
    Qt,
    QRectF
)

from PySide6.QtGui import (
    QImage,
    QPainter,
    QColor,
    QFont,
    QPixmap
)

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QPushButton,
    QFileDialog,
    QMessageBox
)

from applications.laboratory import (
    Laboratory as OriginalLaboratory
)


# ==================================================
# GRAPH COLORS
# ==================================================

BLUE = "#3455D1"

TEAL = "#007C70"

INK = "#172442"

MUTED = "#465B76"

WHITE = "#FFFFFF"

LIGHT = "#EEF3FA"


# ==================================================
# CREATE PERFORMANCE COMPARISON IMAGE
# ==================================================

def make_chart(fixed, weighted, quanta, budgets):

    # High-resolution image for presentation export

    image = QImage(

        1440,

        1120,

        QImage.Format.Format_RGB32

    )

    image.fill(
        QColor(WHITE)
    )

    painter = QPainter(image)

    # Draw at double resolution

    painter.scale(2, 2)

    painter.setRenderHint(

        QPainter.RenderHint.Antialiasing

    )

    # ==============================================
    # DRAW TEXT
    # ==============================================

    def text(

        x,

        y,

        label,

        size=13,

        color=INK,

        bold=False

    ):

        font = QFont(
            "Helvetica Neue"
        )

        font.setPixelSize(size)

        font.setBold(bold)

        painter.setFont(font)

        painter.setPen(
            QColor(color)
        )

        painter.drawText(

            x,

            y,

            str(label)

        )

    # ==============================================
    # DRAW BAR
    # ==============================================

    def bar(x, y, width, height, color):

        if width > 0:

            painter.fillRect(

                QRectF(

                    x,

                    y,

                    width,

                    height

                ),

                QColor(color)

            )

    # ==============================================
    # DRAW COMPARISON SECTION
    # ==============================================

    def section(

        y,

        title,

        rows,

        counts=False

    ):

        # Find the largest value in this section

        peak = max(

            1,

            max(

                max(value1, value2)

                for _, value1, value2 in rows

            )

        )

        # Section background

        bar(

            22,

            y - 18,

            676,

            26,

            LIGHT

        )

        # Section title

        text(

            32,

            y,

            title,

            13,

            INK,

            True

        )

        # Graph scale

        text(

            500,

            y,

            f"Scale   0 to {peak:g}",

            12,

            MUTED

        )

        # Draw each metric

        for index, row in enumerate(rows):

            name, fixed_value, weighted_value = row

            top = y + 20 + index * 48

            # Metric name

            text(

                30,

                top + 19,

                name,

                13,

                INK,

                True

            )

            # Fixed and weighted bars

            values = [

                (fixed_value, BLUE),

                (weighted_value, TEAL)

            ]

            for position, item in enumerate(values):

                value, color = item

                bar_y = top + 17 * position

                # Background track

                bar(

                    210,

                    bar_y,

                    400,

                    11,

                    "#EDF1F7"

                )

                # Actual value

                bar_width = (

                    400 * value / peak

                )

                bar(

                    210,

                    bar_y,

                    bar_width,

                    11,

                    color

                )

                # Numerical label

                if counts:

                    label = str(value)

                else:

                    label = f"{value:.2f}"

                text(

                    622,

                    bar_y + 11,

                    label,

                    12,

                    color,

                    True

                )

    # ==============================================
    # DRAW COMPLETE GRAPH
    # ==============================================

    try:

        # Project branding

        text(

            26,

            26,

            "PULSORS   /   MLQ LABORATORY",

            12,

            BLUE,

            True

        )

        # Main heading

        text(

            26,

            56,

            "CPU scheduling comparison",

            24,

            INK,

            True

        )

        # Experiment configuration

        configuration = (

            f"{fixed.done} processes"

            f"   ·   RR quanta "

            f"{quanta[0]} / {quanta[1]}"

            f"   ·   Queue budgets "

            f"{budgets[0]} / "

            f"{budgets[1]} / "

            f"{budgets[2]}"

            f"   ·   Alert threshold "

            f"{fixed.LIMIT}"

        )

        text(

            26,

            80,

            configuration,

            13,

            MUTED

        )

        # ==========================================
        # LEGEND
        # ==========================================

        legend = [

            (26, BLUE, "Fixed priority"),

            (215, TEAL, "Weighted time slicing")

        ]

        for x, color, name in legend:

            bar(

                x,

                97,

                14,

                12,

                color

            )

            text(

                x + 21,

                108,

                name,

                13,

                INK,

                True

            )

        # ==========================================
        # TIME-BASED PERFORMANCE METRICS
        # ==========================================

        time_metrics = [

            (

                "Average waiting",

                fixed.wait / fixed.done,

                weighted.wait / weighted.done

            ),

            (

                "Average turnaround",

                fixed.turn / fixed.done,

                weighted.turn / weighted.done

            ),

            (

                "Average response",

                fixed.response / fixed.done,

                weighted.response / weighted.done

            ),

            (

                "Longest single wait",

                fixed.peak,

                weighted.peak

            )

        ]

        section(

            143,

            "Time in simulated CPU units",

            time_metrics

        )

        # ==========================================
        # EVENT-BASED PERFORMANCE METRICS
        # ==========================================

        event_metrics = [

            (

                "Context switches",

                fixed.switches,

                weighted.switches

            ),

            (

                "Starvation risk alerts",

                fixed.alerts,

                weighted.alerts

            )

        ]

        section(

            381,

            "Event counts",

            event_metrics,

            True

        )

        # ==========================================
        # CPU UTILIZATION
        # ==========================================

        fixed_utilization = (

            100 * fixed.busy / fixed.time

        )

        weighted_utilization = (

            100 * weighted.busy / weighted.time

        )

        footer = (

            f"Total time   "

            f"{fixed.time} / {weighted.time} units"

            f"      ·      CPU utilization   "

            f"{fixed_utilization:.1f}% / "

            f"{weighted_utilization:.1f}%"

        )

        text(

            26,

            516,

            footer,

            13,

            INK,

            True

        )

        # ==========================================
        # FOOTNOTE
        # ==========================================

        text(

            26,

            541,

            "Values follow the legend order. "

            "Each alert marks a continuous wait "

            "reaching the threshold.",

            12,

            MUTED

        )

    finally:

        painter.end()

    return image


# ==================================================
# LABORATORY WITH PERFORMANCE GRAPHS
# ==================================================

class Laboratory(OriginalLaboratory):

    def __init__(self):

        # Load existing laboratory

        super().__init__()

        # Create new graph page

        page = QWidget()

        layout = QVBoxLayout(page)

        layout.setContentsMargins(

            12, 10, 12, 10

        )

        layout.setSpacing(8)

        # ==========================================
        # HEADER
        # ==========================================

        header = QHBoxLayout()

        title = QLabel(

            "<b>Performance Analysis</b>"

        )

        header.addWidget(title)

        header.addStretch()

        # ==========================================
        # EXPORT BUTTON
        # ==========================================

        self.export_button = QPushButton(

            "Export PNG"

        )

        self.export_button.setCursor(

            Qt.CursorShape.PointingHandCursor

        )

        self.export_button.setStyleSheet("""

            QPushButton {

                background-color: #059669;

                color: white;

                border: none;

                border-radius: 8px;

                padding: 9px 16px;

                font-weight: bold;

            }

            QPushButton:hover {

                background-color: #047857;

            }

            QPushButton:pressed {

                background-color: #065F46;

            }

        """)

        self.export_button.clicked.connect(

            self.export_png

        )

        header.addWidget(

            self.export_button

        )

        layout.addLayout(header)

        # ==========================================
        # GRAPH IMAGE
        # ==========================================

        self.chart = QLabel()

        self.chart.setAlignment(

            Qt.AlignmentFlag.AlignCenter

        )

        self.chart.setStyleSheet("""

            QLabel {

                background-color: white;

                border: none;

                padding: 0px;

            }

        """)

        # ==========================================
        # SCROLLABLE GRAPH AREA
        # ==========================================

        scroll = QScrollArea()

        scroll.setAlignment(

            Qt.AlignmentFlag.AlignHCenter

            | Qt.AlignmentFlag.AlignTop

        )

        scroll.setWidget(

            self.chart

        )

        scroll.setStyleSheet("""

            QScrollArea {

                background-color: #E8EDF6;

                border: 1px solid #CBD5E1;

                border-radius: 10px;

            }

        """)

        layout.addWidget(
            scroll,
            1
        )

        # ==========================================
        # ADD GRAPHS TAB
        # ==========================================

        self.graph_index = self.tabs.addTab(

            page,

            "Graphs"

        )
                # ==========================================
        # CUSTOM TAB APPEARANCE
        # ==========================================

        self.tabs.setStyleSheet("""

            QTabWidget::pane {
                border: 1px solid #CBD5E1;
                border-radius: 12px;
                background: transparent;
                padding: 5px;
            }

            QTabBar::tab {
                background-color: #E2E8F0;
                color: #334155;
                border: none;
                border-radius: 8px;
                padding: 10px 22px;
                margin: 3px;
                font-size: 13px;
                font-weight: bold;
                min-width: 100px;
            }

            QTabBar::tab:selected {
                background-color: #6366F1;
                color: white;
            }

            QTabBar::tab:hover:!selected {
                background-color: #C7D2FE;
                color: #3730A3;
            }

            QTabBar::tab:disabled {
                background-color: #E2E8F0;
                color: #64748B;
            }

        """)

        # Initially disable graph tab

        self.clear_graph()

    # ==============================================
    # CLEAR OLD GRAPH RESULTS
    # ==============================================

    def clear_graph(self):

        self.image = None

        self.chart.clear()

        self.tabs.setTabEnabled(

            self.graph_index,

            False

        )

    # ==============================================
    # RESET SIMULATION
    # ==============================================

    def reset(self):

        # Reset existing laboratory

        super().reset()

        # Clear outdated graphs

        if hasattr(self, "graph_index"):

            self.clear_graph()

    # ==============================================
    # COMPARE BOTH SCHEDULING POLICIES
    # ==============================================

    def compare(self):

        # Use original comparison function

        super().compare()

        if not self.rows:

            return

        # Get current Round Robin parameters

        quanta = (

            self.q1.value(),

            self.q2.value()

        )

        # Get current queue allocations

        budgets = self.budgets()

        # Generate graph using actual results

        self.image = make_chart(

            self.fixed_result,

            self.weighted_result,

            quanta,

            budgets

        )

        # Convert image to Qt display format

        pixmap = QPixmap.fromImage(

            self.image

        )

        # High-resolution MacBook display

        pixmap.setDevicePixelRatio(2)

        self.chart.setPixmap(

            pixmap

        )

        self.chart.adjustSize()

        # Enable graph tab

        self.tabs.setTabEnabled(

            self.graph_index,

            True

        )

        # Open graph automatically

        self.tabs.setCurrentIndex(

            self.graph_index

        )

    # ==============================================
    # EXPORT GRAPH AS PNG
    # ==============================================

    def export_png(self):

        if self.image is None:

            QMessageBox.information(

                self,

                "No Graph",

                "Run a scheduling comparison first."

            )

            return

        # Choose save location

        filename, _ = QFileDialog.getSaveFileName(

            self,

            "Export Scheduling Graph",

            "Pulsors-comparison.png",

            "PNG Image (*.png)"

        )

        if not filename:

            return

        path = Path(filename)

        # Ensure PNG extension

        if path.suffix.lower() != ".png":

            path = Path(

                filename + ".png"

            )

            if path.exists():

                QMessageBox.warning(

                    self,

                    "File Exists",

                    "Please choose another filename."

                )

                return

        # Save high-resolution image

        successful = self.image.save(

            str(path),

            "PNG"

        )

        if successful:

            QMessageBox.information(

                self,

                "Export Successful",

                "Scheduling comparison graph "
                "saved successfully."

            )

        else:

            QMessageBox.warning(

                self,

                "Export Failed",

                "Please select another folder "
                "and try again."

            )