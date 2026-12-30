from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QLineEdit,
    QTextBrowser
)

from html import escape


class BrowserApp(QWidget):

    def __init__(self):

        super().__init__()

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            15, 15, 15, 15
        )

        layout.setSpacing(12)

        toolbar = QHBoxLayout()

        self.home_button = QPushButton("Home")

        self.home_button.clicked.connect(
            self.show_home
        )

        self.address = QLineEdit()

        self.address.setPlaceholderText(
            "Search or enter a website..."
        )

        self.address.returnPressed.connect(
            self.search
        )

        self.go_button = QPushButton("Search")

        self.go_button.clicked.connect(
            self.search
        )

        toolbar.addWidget(self.home_button)
        toolbar.addWidget(self.address)
        toolbar.addWidget(self.go_button)

        layout.addLayout(toolbar)

        self.page = QTextBrowser()

        self.page.setOpenExternalLinks(False)

        layout.addWidget(self.page)

        self.status = QLabel("Pulsors Browser • Ready")

        layout.addWidget(self.status)

        self.show_home()

    def show_home(self):

        self.address.clear()

        self.page.setHtml("""
            <div style="text-align:center;">
                <br><br>
                <h1 style="color:#6366F1;">
                    Pulsors Browser
                </h1>

                <p>Explore your virtual desktop.</p>

                <br>

                <p>Try searching for:</p>

                <p>
                    Operating Systems<br>
                    CPU Scheduling<br>
                    Round Robin<br>
                    Multilevel Queue
                </p>
            </div>
        """)

        self.status.setText("Home")

    def search(self):

        query = self.address.text().strip()

        if not query:
            return

        topics = {
            "operating systems":
                "An operating system manages computer "
                "hardware, software resources and "
                "running processes.",

            "cpu scheduling":
                "CPU scheduling determines which ready "
                "process receives CPU execution time.",

            "round robin":
                "Round Robin assigns each process a "
                "fixed time quantum in cyclic order.",

            "multilevel queue":
                "Multilevel Queue Scheduling divides "
                "processes into separate queues with "
                "their own scheduling policies."
        }

        result = topics.get(
            query.lower(),
            "This is a simulated browser search. "
            "No external website was contacted."
        )

        safe_query = escape(query)

        self.page.setHtml(f"""
            <h2 style="color:#6366F1;">
                {safe_query}
            </h2>

            <p>{result}</p>

            <br>

            <p>
                Pulsors Virtual Browser
            </p>
        """)

        self.status.setText(
            "Search completed."
        )