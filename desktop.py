from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFrame,
    QDialog,
    QGraphicsDropShadowEffect,
    QStackedLayout
)

from PySide6.QtCore import (
    Qt,
    QTimer,
    QDateTime,
    QSettings,
    QPointF
)

from PySide6.QtGui import (
    QColor,
    QPainter,
    QLinearGradient,
    QRadialGradient,
    QFont
)

from components.window_manager import WindowManager

from applications.notes import NotesApp
from applications.browser import BrowserApp
from applications.music import MusicApp


class Desktop(QWidget):

    def __init__(self):

        super().__init__()

        self.setWindowTitle("Pulsors")

        self.resize(1280, 800)

        self.setMinimumSize(900, 650)

        # Store desktop preferences

        self.preferences = QSettings(
            "Pulsors",
            "Desktop"
        )

        self.dark_mode = self.preferences.value(
            "dark_mode",
            False,
            type=bool
        )

        self.app_windows = {}

        # Available applications

        self.applications = [
            ("🌐", "Browser"),
            ("🎵", "Music"),
            ("📝", "Notes"),
            ("💻", "Code Editor"),
            ("📁", "Files"),
            ("🛡️", "Antivirus"),
            ("🔄", "System Update"),
            ("☁️", "Cloud Backup"),
            ("📊", "Activity Monitor"),
            ("🧪", "Laboratory"),
            ("⚙️", "Settings")
        ]

        self.create_interface()

        self.apply_theme()

        # Live desktop clock

        self.timer = QTimer(self)

        self.timer.timeout.connect(
            self.update_clock
        )

        self.timer.start(1000)

        self.update_clock()

    # ==========================================
    # DESKTOP WALLPAPER
    # ==========================================

    def paintEvent(self, event):

        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        width = self.width()

        height = self.height()

        gradient = QLinearGradient(
            0,
            0,
            width,
            height
        )

        if self.dark_mode:

            gradient.setColorAt(
                0,
                QColor("#090D22")
            )

            gradient.setColorAt(
                0.5,
                QColor("#19183D")
            )

            gradient.setColorAt(
                1,
                QColor("#102749")
            )

            glow1 = QColor(
                112, 65, 255, 145
            )

            glow2 = QColor(
                40, 139, 255, 100
            )

            glow3 = QColor(
                185, 80, 220, 75
            )

        else:

            gradient.setColorAt(
                0,
                QColor("#E3EEFF")
            )

            gradient.setColorAt(
                0.5,
                QColor("#E8DDFF")
            )

            gradient.setColorAt(
                1,
                QColor("#C9E8FF")
            )

            glow1 = QColor(
                169, 131, 255, 160
            )

            glow2 = QColor(
                90, 180, 255, 125
            )

            glow3 = QColor(
                255, 170, 220, 110
            )

        painter.fillRect(
            self.rect(),
            gradient
        )

        # Wallpaper glow effects

        circles = [
            (0.25, 0.30, 0.55, glow1),
            (0.80, 0.70, 0.50, glow2),
            (0.75, 0.15, 0.40, glow3)
        ]

        for x, y, radius, color in circles:

            radial = QRadialGradient(
                QPointF(
                    width * x,
                    height * y
                ),
                width * radius
            )

            transparent = QColor(color)

            transparent.setAlpha(0)

            radial.setColorAt(
                0,
                color
            )

            radial.setColorAt(
                1,
                transparent
            )

            painter.fillRect(
                self.rect(),
                radial
            )

        painter.end()

    # ==========================================
    # MAIN INTERFACE
    # ==========================================

    def create_interface(self):

        self.main_layout = QVBoxLayout(self)

        self.main_layout.setContentsMargins(
            0, 0, 0, 0
        )

        self.main_layout.setSpacing(0)

        # Top navigation bar

        self.create_topbar()

        # Desktop workspace

        self.desktop_area = QWidget()

        self.desktop_layout = QVBoxLayout(
            self.desktop_area
        )

        self.desktop_layout.setContentsMargins(
            18, 12, 18, 20
        )

        self.desktop_layout.setSpacing(12)

        self.main_layout.addWidget(
            self.desktop_area,
            1
        )

        # Main workspace

        self.workspace = QWidget()

        self.workspace_layout = QHBoxLayout(
            self.workspace
        )

        self.workspace_layout.setContentsMargins(
            0, 0, 0, 0
        )

        self.workspace_layout.setSpacing(8)

        self.desktop_layout.addWidget(
            self.workspace,
            1
        )

        # Desktop shortcuts

        self.create_shortcuts()

        # Application workspace

        self.center_area = QWidget()

        self.center_layout = QStackedLayout(
            self.center_area
        )

        self.center_layout.setContentsMargins(
            0, 0, 0, 0
        )

        self.center_layout.setStackingMode(
            QStackedLayout.StackingMode.StackAll
        )

        self.workspace_layout.addWidget(
            self.center_area,
            1
        )

        # Desktop clock and branding

        self.create_desktop_content()

        # Internal application window manager

        self.window_manager = WindowManager(
            self.center_area
        )

        self.center_layout.addWidget(
            self.window_manager
        )

        self.window_manager.apps_changed.connect(
            self.update_dock_indicators
        )

        self.window_manager.hide()

        # Floating application dock

        self.create_dock()

    # ==========================================
    # TOP NAVIGATION BAR
    # ==========================================

    def create_topbar(self):

        self.topbar = QFrame()

        self.topbar.setFixedHeight(42)

        layout = QHBoxLayout(
            self.topbar
        )

        layout.setContentsMargins(
            22, 0, 22, 0
        )

        layout.setSpacing(18)

        # Logo

        self.logo = QLabel("∿  Pulsors")

        self.logo.setFont(
            QFont(
                "Helvetica Neue",
                16,
                QFont.Weight.Bold
            )
        )

        layout.addWidget(self.logo)

        # Menu buttons

        self.menu_buttons = []

        menu_items = [
            "Desktop",
            "Applications",
            "Activity Monitor",
            "Settings"
        ]

        for name in menu_items:

            button = QPushButton(name)

            button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )

            button.clicked.connect(
                lambda checked=False, app=name:
                self.open_application(app)
            )

            self.menu_buttons.append(
                button
            )

            layout.addWidget(button)

        layout.addStretch()

        # Theme switching button

        self.theme_button = QPushButton()

        self.theme_button.setFixedSize(
            36, 32
        )

        self.theme_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.theme_button.setToolTip(
            "Switch appearance"
        )

        self.theme_button.clicked.connect(
            self.toggle_theme
        )

        layout.addWidget(
            self.theme_button
        )

        # Clock

        self.clock_label = QLabel()

        self.clock_label.setFont(
            QFont(
                "Helvetica Neue",
                12
            )
        )

        layout.addWidget(
            self.clock_label
        )

        self.main_layout.addWidget(
            self.topbar
        )

    # ==========================================
    # DESKTOP SHORTCUTS
    # ==========================================

    def create_shortcuts(self):

        self.shortcut_container = QWidget()

        self.shortcut_container.setFixedWidth(
            150
        )

        shortcut_layout = QVBoxLayout(
            self.shortcut_container
        )

        shortcut_layout.setContentsMargins(
            0, 10, 0, 0
        )

        shortcut_layout.setSpacing(10)

        self.shortcuts = []

        desktop_apps = [
            ("📁", "Files"),
            ("🌐", "Browser"),
            ("📝", "Notes"),
            ("🎵", "Music"),
            ("📊", "Activity Monitor")
        ]

        for icon, name in desktop_apps:

            button = QPushButton(
                f"{icon}\n{name}"
            )

            button.setFixedSize(
                150, 80
            )

            button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )

            button.setToolTip(name)

            button.clicked.connect(
                lambda checked=False, app=name:
                self.open_application(app)
            )

            shortcut_layout.addWidget(
                button
            )

            self.shortcuts.append(
                button
            )

        shortcut_layout.addStretch()

        self.workspace_layout.addWidget(
            self.shortcut_container
        )

    # ==========================================
    # DESKTOP CLOCK AND BRANDING
    # ==========================================

    def create_desktop_content(self):

        self.branding_widget = QWidget()

        layout = QVBoxLayout(
            self.branding_widget
        )

        layout.setContentsMargins(
            0, 0, 150, 0
        )

        layout.setSpacing(8)

        layout.addStretch()

        # Large desktop clock

        self.big_clock = QLabel()

        self.big_clock.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.big_clock.setFont(
            QFont(
                "Helvetica Neue",
                70,
                QFont.Weight.Light
            )
        )

        layout.addWidget(
            self.big_clock
        )

        # Date

        self.date_label = QLabel()

        self.date_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.date_label.setFont(
            QFont(
                "Helvetica Neue",
                17
            )
        )

        layout.addWidget(
            self.date_label
        )

        layout.addSpacing(30)

        # Pulsors branding

        self.brand_label = QLabel(
            "P U L S O R S"
        )

        self.brand_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.brand_label.setFont(
            QFont(
                "Helvetica Neue",
                19,
                QFont.Weight.Bold
            )
        )

        layout.addWidget(
            self.brand_label
        )

        # Subtitle

        self.subtitle = QLabel(
            "Interactive CPU Scheduling Simulator"
        )

        self.subtitle.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.subtitle.setFont(
            QFont(
                "Helvetica Neue",
                12
            )
        )

        layout.addWidget(
            self.subtitle
        )

        layout.addStretch()

        self.center_layout.addWidget(
            self.branding_widget
        )

    # ==========================================
    # FLOATING DOCK
    # ==========================================

    def create_dock(self):

        dock_container = QHBoxLayout()

        dock_container.addStretch()

        self.dock = QFrame()

        self.dock.setObjectName(
            "dock"
        )

        self.dock.setFixedHeight(
            86
        )

        dock_layout = QHBoxLayout(
            self.dock
        )

        dock_layout.setContentsMargins(
            14, 8, 14, 8
        )

        dock_layout.setSpacing(8)

        self.dock_buttons = []

        for icon, name in self.applications:

            button = QPushButton(icon)

            button.setFixedSize(
                56, 56
            )

            button.setFont(
                QFont(
                    "Apple Color Emoji",
                    27
                )
            )

            button.setToolTip(name)

            button.setProperty(
                "running",
                False
            )

            button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )

            button.clicked.connect(
                lambda checked=False, app=name:
                self.open_application(app)
            )

            self.dock_buttons.append(
                button
            )

            dock_layout.addWidget(
                button
            )

        # Dock shadow

        shadow = QGraphicsDropShadowEffect()

        shadow.setBlurRadius(35)

        shadow.setOffset(
            0, 8
        )

        shadow.setColor(
            QColor(
                10, 15, 50, 55
            )
        )

        self.dock.setGraphicsEffect(
            shadow
        )

        dock_container.addWidget(
            self.dock
        )

        dock_container.addStretch()

        self.desktop_layout.addLayout(
            dock_container
        )

    # ==========================================
    # CLOCK
    # ==========================================

    def update_clock(self):

        now = QDateTime.currentDateTime()

        self.clock_label.setText(
            now.toString(
                "ddd d MMM   hh:mm AP"
            )
        )

        self.big_clock.setText(
            now.toString("hh:mm")
        )

        self.date_label.setText(
            now.toString(
                "dddd, MMMM d"
            )
        )

    # ==========================================
    # THEME SWITCHING
    # ==========================================

    def toggle_theme(self):

        self.set_theme(
            not self.dark_mode
        )

    def set_theme(self, dark):

        self.dark_mode = dark

        self.preferences.setValue(
            "dark_mode",
            self.dark_mode
        )

        self.apply_theme()

        self.update()

    # ==========================================
    # LIGHT AND DARK THEMES
    # ==========================================

    def apply_theme(self):

        if self.dark_mode:

            text = "#F8FAFC"

            secondary = "#CBD5E1"

            topbar_color = (
                "rgba(15, 23, 42, 175)"
            )

            dock_color = (
                "rgba(30, 41, 65, 185)"
            )

            border = (
                "rgba(255, 255, 255, 45)"
            )

            hover = (
                "rgba(255, 255, 255, 35)"
            )

            icon_background = (
                "rgba(255, 255, 255, 15)"
            )

            self.theme_button.setText(
                "☀"
            )

        else:

            text = "#1E293B"

            secondary = "#475569"

            topbar_color = (
                "rgba(255, 255, 255, 155)"
            )

            dock_color = (
                "rgba(255, 255, 255, 165)"
            )

            border = (
                "rgba(255, 255, 255, 200)"
            )

            hover = (
                "rgba(255, 255, 255, 145)"
            )

            icon_background = (
                "rgba(255, 255, 255, 65)"
            )

            self.theme_button.setText(
                "☾"
            )

        # Top navigation bar

        self.topbar.setStyleSheet(f"""

            QFrame {{
                background-color: {topbar_color};
                border: none;
            }}

            QLabel {{
                color: {text};
                background: transparent;
            }}

        """)

        # Menu buttons

        for button in self.menu_buttons:

            button.setStyleSheet(f"""

                QPushButton {{
                    background: transparent;
                    border: none;
                    color: {text};
                    font-size: 13px;
                    padding: 5px 8px;
                    border-radius: 7px;
                }}

                QPushButton:hover {{
                    background-color: {hover};
                }}

            """)

        # Theme button

        self.theme_button.setStyleSheet(f"""

            QPushButton {{
                background: transparent;
                border: none;
                border-radius: 10px;
                color: {text};
                font-size: 22px;
            }}

            QPushButton:hover {{
                background-color: {hover};
            }}

        """)

        # Desktop text

        for label in [
            self.big_clock,
            self.date_label,
            self.brand_label
        ]:

            label.setStyleSheet(f"""

                color: {text};
                background: transparent;

            """)

        self.subtitle.setStyleSheet(f"""

            color: {secondary};
            background: transparent;

        """)

        # Shortcut buttons

        for button in self.shortcuts:

            button.setStyleSheet(f"""

                QPushButton {{
                    background: transparent;
                    border: 1px solid transparent;
                    border-radius: 15px;
                    color: {text};
                    font-size: 16px;
                    padding: 5px;
                }}

                QPushButton:hover {{
                    background-color: {hover};
                    border: 1px solid {border};
                }}

            """)

        # Floating dock

        self.dock.setStyleSheet(f"""

            QFrame#dock {{
                background-color: {dock_color};
                border: 1px solid {border};
                border-radius: 25px;
            }}

        """)

        # Dock icons

        for button in self.dock_buttons:

            button.setStyleSheet(f"""

                QPushButton {{
                    background-color: {icon_background};
                    border: 1px solid transparent;
                    border-radius: 16px;
                }}

                QPushButton:hover {{
                    background-color: {hover};
                    border: 1px solid {border};
                }}

                QPushButton:pressed {{
                    background-color:
                        rgba(120, 100, 255, 80);
                }}

                QPushButton[running="true"] {{
                    border-bottom: 3px solid #8B5CF6;
                    background-color:
                        rgba(139, 92, 246, 45);
                }}

            """)

        # Update application window themes

        if hasattr(self, "window_manager"):

            self.window_manager.apply_theme(
                self.dark_mode
            )

    # ==========================================
    # OPEN APPLICATIONS
    # ==========================================

    def open_application(self, name):

        # Return to desktop

        if name == "Desktop":

            self.window_manager.minimize_all()

            self.branding_widget.show()

            return

        # Select application

        application_classes = {

            "Browser": BrowserApp,

            "Music": MusicApp,

            "Notes": NotesApp,

            "Settings": self.create_settings,

            "Applications":
                self.create_application_launcher

        }

        # Bring application layer forward

        self.center_layout.setCurrentWidget(
            self.window_manager
        )

        self.window_manager.show()

        self.window_manager.raise_()

        # Open a functional application

        if name in application_classes:

            self.window_manager.open_app(
                name,
                application_classes[name]
            )

        # Open temporary application

        else:

            self.window_manager.open_app(
                name,
                lambda: self.create_placeholder(
                    name
                )
            )

        self.update_dock_indicators()

    # ==========================================
    # APPLICATION LAUNCHER
    # ==========================================

    def create_application_launcher(self):

        widget = QWidget()

        layout = QVBoxLayout(widget)

        layout.setContentsMargins(
            20, 20, 20, 20
        )

        title = QLabel(
            "<h2>Applications</h2>"
        )

        title.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(title)

        grid = QGridLayout()

        grid.setSpacing(12)

        for index, item in enumerate(
            self.applications
        ):

            icon, name = item

            button = QPushButton(
                f"{icon}\n{name}"
            )

            button.setMinimumHeight(
                60
            )

            button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )

            button.clicked.connect(
                lambda checked=False, app=name:
                self.open_application(app)
            )

            row = index // 3

            column = index % 3

            grid.addWidget(
                button,
                row,
                column
            )

        layout.addLayout(grid)

        layout.addStretch()

        return widget

    # ==========================================
    # TEMPORARY APPLICATION WINDOWS
    # ==========================================

    def create_placeholder(self, name):

        widget = QWidget()

        layout = QVBoxLayout(widget)

        layout.setContentsMargins(
            30, 30, 30, 30
        )

        layout.setSpacing(15)

        # Find application icon

        icon = next(
            (
                app_icon
                for app_icon, app_name
                in self.applications
                if app_name == name
            ),
            "💻"
        )

        icon_label = QLabel(
            f"<span style='font-size:55px;'>"
            f"{icon}</span>"
        )

        icon_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        title = QLabel(
            f"<h2>{name}</h2>"
        )

        title.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        description = QLabel(
            "This application is currently "
            "under development."
        )

        description.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        description.setWordWrap(True)

        layout.addStretch()

        layout.addWidget(icon_label)

        layout.addWidget(title)

        layout.addWidget(description)

        layout.addStretch()

        return widget

    # ==========================================
    # RUNNING APPLICATION INDICATORS
    # ==========================================

    def update_dock_indicators(self):

        for button in self.dock_buttons:

            name = button.toolTip()

            active = (
                self.window_manager.is_running(
                    name
                )
            )

            button.setProperty(
                "running",
                active
            )

            button.style().unpolish(
                button
            )

            button.style().polish(
                button
            )

            button.update()

        # Return to wallpaper when all apps close

        if not self.window_manager.windows:

            self.window_manager.hide()

            self.center_layout.setCurrentWidget(
                self.branding_widget
            )

            self.branding_widget.show()

    # ==========================================
    # SETTINGS APPLICATION
    # ==========================================

    def create_settings(self):

        widget = QWidget()

        layout = QVBoxLayout(widget)

        layout.setContentsMargins(
            30, 25, 30, 25
        )

        layout.setSpacing(16)

        title = QLabel(
            "<h2>Appearance</h2>"
        )

        layout.addWidget(title)

        description = QLabel(
            "Personalize your Pulsors desktop."
        )

        layout.addWidget(description)

        # Theme selection

        theme_layout = QHBoxLayout()

        light_button = QPushButton(
            "☀  Light Mode"
        )

        dark_button = QPushButton(
            "☾  Dark Mode"
        )

        light_button.setMinimumHeight(
            55
        )

        dark_button.setMinimumHeight(
            55
        )

        light_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        dark_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        light_button.clicked.connect(
            lambda: self.set_theme(False)
        )

        dark_button.clicked.connect(
            lambda: self.set_theme(True)
        )

        theme_layout.addWidget(
            light_button
        )

        theme_layout.addWidget(
            dark_button
        )

        layout.addLayout(theme_layout)

        layout.addSpacing(10)

        about_title = QLabel(
            "<h3>About Pulsors</h3>"
        )

        layout.addWidget(about_title)

        about_text = QLabel(
            "Pulsors is an educational virtual "
            "operating system designed to visualize "
            "Multilevel Queue CPU Scheduling."
        )

        about_text.setWordWrap(True)

        layout.addWidget(about_text)

        layout.addStretch()

        version = QLabel(
            "Pulsors 1.0  •  Educational OS Simulator"
        )

        layout.addWidget(version)

        return widget


# ==============================================
# COMPATIBILITY
# ==============================================

PulsorsDesktop = Desktop

DesktopWindow = Desktop