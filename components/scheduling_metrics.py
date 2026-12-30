from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QFrame
)

from PySide6.QtCore import Qt


# ==================================================
# PULSORS SCHEDULING METRICS
# ==================================================

class SchedulingMetrics(QWidget):

    def __init__(self):

        super().__init__()

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            0, 0, 0, 0
        )

        layout.setSpacing(5)

        # ==========================================
        # PERFORMANCE CARDS
        # ==========================================

        cards = QHBoxLayout()

        cards.setSpacing(7)

        # Context switches

        self.switch_card, self.switch_value = (

            self.create_card(

                "Context Switches",

                "#4F46E5",

                "#EEF2FF"

            )

        )

        # Starvation alerts

        self.alert_card, self.alert_value = (

            self.create_card(

                "Starvation Alerts",

                "#DC2626",

                "#FEF2F2"

            )

        )

        # Longest waiting time

        self.wait_card, self.wait_value = (

            self.create_card(

                "Longest Wait",

                "#D97706",

                "#FFFBEB"

            )

        )

        # Active warnings

        self.risk_card, self.risk_value = (

            self.create_card(

                "At Risk Now",

                "#9333EA",

                "#FAF5FF"

            )

        )

        cards.addWidget(
            self.switch_card,
            1
        )

        cards.addWidget(
            self.alert_card,
            1
        )

        cards.addWidget(
            self.wait_card,
            1
        )

        cards.addWidget(
            self.risk_card,
            1
        )

        layout.addLayout(cards)

        # ==========================================
        # STARVATION WARNING
        # ==========================================

        self.warning = QLabel()

        self.warning.setTextFormat(
            Qt.TextFormat.PlainText
        )

        self.warning.setWordWrap(True)

        self.warning.setMinimumHeight(
            30
        )

        layout.addWidget(
            self.warning
        )

        # ==========================================
        # LAST CONTEXT SWITCH
        # ==========================================

        self.last_switch_label = QLabel()

        self.last_switch_label.setTextFormat(
            Qt.TextFormat.PlainText
        )

        self.last_switch_label.setWordWrap(True)

        self.last_switch_label.setStyleSheet("""

            QLabel {

                background-color: transparent;

                color: #8492A6;

                font-size: 11px;

                padding: 2px;

            }

        """)

        layout.addWidget(
            self.last_switch_label
        )

    # ==============================================
    # CREATE PERFORMANCE CARD
    # ==============================================

    def create_card(self, title, color, background):

        card = QFrame()

        card.setObjectName(
            "MetricCard"
        )

        card.setStyleSheet(f"""

            QFrame#MetricCard {{

                background-color: {background};

                border: none;

                border-radius: 9px;

            }}

        """)

        layout = QVBoxLayout(card)

        layout.setContentsMargins(
            5, 5, 5, 5
        )

        layout.setSpacing(1)

        # Card title

        title_label = QLabel(title)

        title_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        title_label.setStyleSheet("""

            QLabel {

                background-color: transparent;

                color: #475569;

                font-size: 11px;

                border: none;

            }

        """)

        # Card value

        value = QLabel("0")

        value.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        value.setStyleSheet(f"""

            QLabel {{

                background-color: transparent;

                color: {color};

                font-size: 19px;

                font-weight: bold;

                border: none;

            }}

        """)

        layout.addWidget(
            title_label
        )

        layout.addWidget(
            value
        )

        return card, value

    # ==============================================
    # UPDATE PERFORMANCE STATISTICS
    # ==============================================

    def show_stats(self, scheduler):

        # Update context switches

        self.switch_value.setText(

            str(scheduler.switches)

        )

        # Update starvation alerts

        self.alert_value.setText(

            str(scheduler.alerts)

        )

        # Update maximum continuous waiting time

        self.wait_value.setText(

            str(scheduler.peak)

        )

        # Find processes at risk

        risks = scheduler.at_risk()

        self.risk_value.setText(

            str(len(risks))

        )

        # ==========================================
        # ACTIVE STARVATION WARNING
        # ==========================================

        if risks:

            # Select longest-waiting task

            longest = max(

                risks,

                key=lambda process: process.streak

            )

            message = (

                f"⚠ Starvation risk: "

                f"{longest.app} "

                f"(Q{longest.queue}) "

                f"has waited {longest.streak} units."

            )

            if len(risks) > 1:

                message += (

                    f"  +{len(risks) - 1} more."

                )

            self.warning.setText(

                message

            )

            self.warning.setStyleSheet("""

                QLabel {

                    background-color: #FEE2E2;

                    color: #B91C1C;

                    border: 1px solid #FCA5A5;

                    border-radius: 8px;

                    font-size: 12px;

                    font-weight: bold;

                    padding: 6px;

                }

            """)

            # Show all at-risk processes on hover

            tooltip = "\n".join(

                f"{process.app} | "

                f"Q{process.queue} | "

                f"{process.streak} units"

                for process in risks

            )

            self.warning.setToolTip(

                tooltip

            )

        # ==========================================
        # NO CURRENT STARVATION RISK
        # ==========================================

        else:

            message = (

                f"No active starvation risk • "

                f"Threshold: {scheduler.LIMIT} units"

            )

            if scheduler.last_alert:

                message += (

                    f" • Last alert: "

                    f"{scheduler.last_alert}"

                )

            self.warning.setText(

                message

            )

            self.warning.setToolTip("")

            self.warning.setStyleSheet("""

                QLabel {

                    background-color: #DCFCE7;

                    color: #166534;

                    border: 1px solid #BBF7D0;

                    border-radius: 8px;

                    font-size: 12px;

                    padding: 6px;

                }

            """)

        # ==========================================
        # DISPLAY LAST CONTEXT SWITCH
        # ==========================================

        if scheduler.last_switch:

            self.last_switch_label.setText(

                f"Last context switch: "

                f"{scheduler.last_switch}"

            )

        else:

            self.last_switch_label.setText(

                "Last context switch: None"

            )