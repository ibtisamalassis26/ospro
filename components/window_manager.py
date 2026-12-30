from PySide6.QtWidgets import (
    QWidget,
    QFrame,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QMdiArea,
    QMdiSubWindow,
    QGraphicsDropShadowEffect,
    QSizeGrip
)

from PySide6.QtCore import (
    Qt,
    Signal,
    QPoint,
    QRect
)

from PySide6.QtGui import (
    QColor,
    QBrush,
    QFont
)

from shiboken6 import isValid


# ==================================================
# CUSTOM TITLE BAR
# ==================================================

class TitleBar(QFrame):

    def __init__(self, name, app_window):

        super().__init__()

        self.app_window = app_window

        self.drag_position = QPoint()

        self.dragging = False

        self.setObjectName("TitleBar")

        self.setFixedHeight(44)

        layout = QHBoxLayout(self)

        layout.setContentsMargins(
            16, 0, 16, 0
        )

        layout.setSpacing(8)

        # Window control buttons

        self.close_button = self.create_button(
            "#FF5F57",
            "Close"
        )

        self.minimize_button = self.create_button(
            "#FFBD2E",
            "Minimize"
        )

        self.maximize_button = self.create_button(
            "#28C840",
            "Maximize / Restore"
        )

        self.close_button.clicked.connect(
            self.app_window.close
        )

        self.minimize_button.clicked.connect(
            self.app_window.minimize_window
        )

        self.maximize_button.clicked.connect(
            self.app_window.toggle_maximize
        )

        layout.addWidget(self.close_button)

        layout.addWidget(self.minimize_button)

        layout.addWidget(self.maximize_button)

        layout.addStretch()

        # Application title

        self.title = QLabel(name)

        self.title.setFont(
            QFont(
                "Helvetica Neue",
                13,
                QFont.Weight.Bold
            )
        )

        self.title.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.title.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents
        )

        layout.addWidget(self.title)

        layout.addStretch()

        layout.addSpacing(58)

    # ==============================================
    # CREATE WINDOW BUTTON
    # ==============================================

    def create_button(self, color, tooltip):

        button = QPushButton()

        button.setFixedSize(14, 14)

        button.setToolTip(tooltip)

        button.setAccessibleName(tooltip)

        button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        button.setStyleSheet(f"""

            QPushButton {{
                background-color: {color};
                border: none;
                border-radius: 7px;
                padding: 0px;
            }}

            QPushButton:hover {{
                border: 1px solid rgba(0, 0, 0, 90);
            }}

            QPushButton:pressed {{
                border: 2px solid rgba(0, 0, 0, 120);
            }}

        """)

        return button

    # ==============================================
    # START DRAGGING
    # ==============================================

    def mousePressEvent(self, event):

        if not isValid(self.app_window):
            return

        if event.button() == Qt.MouseButton.LeftButton:

            self.app_window.raise_()

            area = self.app_window.mdiArea()

            if area is not None:

                area.setActiveSubWindow(
                    self.app_window
                )

            if not self.app_window.maximized:

                self.dragging = True

                self.drag_position = (
                    event.globalPosition().toPoint()
                    - self.app_window.pos()
                )

            event.accept()

        else:

            super().mousePressEvent(event)

    # ==============================================
    # MOVE WINDOW
    # ==============================================

    def mouseMoveEvent(self, event):

        if not isValid(self.app_window):
            return

        if (
            self.dragging
            and not self.app_window.maximized
            and event.buttons()
            & Qt.MouseButton.LeftButton
        ):

            new_position = (
                event.globalPosition().toPoint()
                - self.drag_position
            )

            area = self.app_window.mdiArea()

            if area is not None:

                width = area.viewport().width()

                height = area.viewport().height()

                max_x = max(
                    0,
                    width - self.app_window.width()
                )

                max_y = max(
                    0,
                    height - self.app_window.height()
                )

                x = max(
                    0,
                    min(new_position.x(), max_x)
                )

                y = max(
                    0,
                    min(new_position.y(), max_y)
                )

                self.app_window.move(x, y)

            event.accept()

        else:

            super().mouseMoveEvent(event)

    # ==============================================
    # STOP DRAGGING
    # ==============================================

    def mouseReleaseEvent(self, event):

        self.dragging = False

        super().mouseReleaseEvent(event)

    # ==============================================
    # DOUBLE CLICK TO MAXIMIZE
    # ==============================================

    def mouseDoubleClickEvent(self, event):

        if not isValid(self.app_window):
            return

        if event.button() == Qt.MouseButton.LeftButton:

            self.dragging = False

            self.app_window.toggle_maximize()

            event.accept()

        else:

            super().mouseDoubleClickEvent(event)

    # ==============================================
    # TITLE BAR THEME
    # ==============================================

    def apply_theme(self, dark_mode):

        if dark_mode:

            background = "#202A40"

            text = "#F8FAFC"

            border = "#334155"

        else:

            background = "#F5F6FC"

            text = "#1E293B"

            border = "#E2E8F0"

        self.setStyleSheet(f"""

            QFrame#TitleBar {{
                background-color: {background};
                border: none;
                border-bottom: 1px solid {border};
                border-top-left-radius: 17px;
                border-top-right-radius: 17px;
            }}

            QLabel {{
                background: transparent;
                color: {text};
                border: none;
            }}

        """)


# ==================================================
# APPLICATION WINDOW
# ==================================================

class AppWindow(QMdiSubWindow):

    closed = Signal(str)

    def __init__(self, name, content):

        super().__init__()

        self.app_name = name

        self.content = content

        self.maximized = False

        self.saved_geometry = QRect()

        self.closing = False

        self.setWindowTitle(name)

        # Remove default Qt title bar

        self.setWindowFlags(
            Qt.WindowType.SubWindow
            | Qt.WindowType.FramelessWindowHint
        )

        # Window manager controls deletion

        self.setAttribute(
            Qt.WidgetAttribute.WA_DeleteOnClose,
            False
        )

        self.setAutoFillBackground(False)

        self.setMinimumSize(350, 280)

        self.setStyleSheet("""

            QMdiSubWindow {
                background-color: transparent;
                border: none;
            }

        """)

        # Main container

        self.container = QWidget()

        self.container.setObjectName(
            "WindowContainer"
        )

        self.container.setStyleSheet("""

            QWidget#WindowContainer {
                background-color: transparent;
                border: none;
            }

        """)

        outer_layout = QVBoxLayout(
            self.container
        )

        outer_layout.setContentsMargins(
            14, 12, 14, 18
        )

        outer_layout.setSpacing(0)

        # Window surface

        self.surface = QFrame()

        self.surface.setObjectName(
            "WindowSurface"
        )

        surface_layout = QVBoxLayout(
            self.surface
        )

        surface_layout.setContentsMargins(
            1, 1, 1, 1
        )

        surface_layout.setSpacing(0)

        # Custom title bar

        self.title_bar = TitleBar(
            name,
            self
        )

        surface_layout.addWidget(
            self.title_bar
        )

        # Application content

        self.content.setObjectName(
            "AppContent"
        )

        self.content.setAttribute(
            Qt.WidgetAttribute.WA_StyledBackground,
            True
        )

        surface_layout.addWidget(
            self.content,
            1
        )

        # Resize grip

        self.grip_container = QWidget()

        self.grip_container.setObjectName(
            "GripContainer"
        )

        self.grip_container.setFixedHeight(18)

        grip_layout = QHBoxLayout(
            self.grip_container
        )

        grip_layout.setContentsMargins(
            0, 0, 5, 2
        )

        grip_layout.addStretch()

        self.resize_grip = QSizeGrip(
            self.grip_container
        )

        self.resize_grip.setFixedSize(
            16, 16
        )

        grip_layout.addWidget(
            self.resize_grip
        )

        surface_layout.addWidget(
            self.grip_container
        )

        outer_layout.addWidget(
            self.surface
        )

        self.setWidget(self.container)

        # Window shadow

        self.shadow = QGraphicsDropShadowEffect(
            self.surface
        )

        self.shadow.setBlurRadius(24)

        self.shadow.setOffset(0, 5)

        self.shadow.setColor(
            QColor(15, 23, 42, 65)
        )

        self.surface.setGraphicsEffect(
            self.shadow
        )

        # Default window size

        self.set_default_size()

    # ==============================================
    # DEFAULT WINDOW SIZES
    # ==============================================

    def set_default_size(self):

        sizes = {

            "Browser": (680, 480),

            "Notes": (540, 430),

            "Music": (440, 460),

            "Files": (650, 450),

            "Code Editor": (700, 500),

            "Settings": (500, 410),

            "Applications": (600, 460),

            "Activity Monitor": (850, 580),

            "Laboratory": (850, 580),

            "Antivirus": (500, 400),

            "Cloud Backup": (500, 400),

            "System Update": (500, 400)

        }

        width, height = sizes.get(
            self.app_name,
            (550, 420)
        )

        self.resize(width, height)

    # ==============================================
    # MINIMIZE WINDOW
    # ==============================================

    def minimize_window(self):

        if self.closing:
            return

        area = self.mdiArea()

        self.hide()

        if area is not None and isValid(area):

            area.check_visible_windows()

    # ==============================================
    # MAXIMIZE AND RESTORE
    # ==============================================

    def toggle_maximize(self):

        if self.closing:
            return

        area = self.mdiArea()

        if area is None or not isValid(area):
            return

        if self.maximized:

            self.maximized = False

            if self.saved_geometry.isValid():

                self.setGeometry(
                    self.saved_geometry
                )

            self.resize_grip.show()

            self.shadow.setEnabled(True)

            area.fit_window(self)

        else:

            self.saved_geometry = self.geometry()

            self.maximized = True

            self.setGeometry(
                area.viewport().rect()
            )

            self.resize_grip.hide()

            self.shadow.setEnabled(False)

        self.raise_()

    # ==============================================
    # CLOSE WINDOW SAFELY
    # ==============================================

    def closeEvent(self, event):

        if self.closing:

            event.accept()

            return

        self.closing = True

        # Stop simulated music playback on close

        if hasattr(self.content, "timer"):

            timer = self.content.timer

            if timer is not None and isValid(timer):

                timer.stop()

        self.hide()

        event.accept()

        # Notify manager before deleting the window

        self.closed.emit(self.app_name)

    # ==============================================
    # WINDOW APPEARANCE
    # ==============================================

    def apply_theme(self, dark_mode):

        if self.closing:
            return

        if dark_mode:

            background = "#182236"

            text = "#F1F5F9"

            secondary = "#CBD5E1"

            field = "#10192B"

            border = "#334155"

            button = "#7C6BF2"

            button_hover = "#8B7BFF"

            shadow_color = QColor(
                0, 0, 0, 120
            )

        else:

            background = "#FFFFFF"

            text = "#1E293B"

            secondary = "#475569"

            field = "#F4F6FC"

            border = "#E2E8F0"

            button = "#6C63EE"

            button_hover = "#574FD8"

            shadow_color = QColor(
                30, 41, 59, 65
            )

        self.shadow.setColor(
            shadow_color
        )

        # Window surface

        self.surface.setStyleSheet(f"""

            QFrame#WindowSurface {{
                background-color: {background};
                border: 1px solid {border};
                border-radius: 18px;
            }}

            QWidget#GripContainer {{
                background: transparent;
                border: none;
            }}

            QSizeGrip {{
                background: transparent;
                border: none;
            }}

        """)

        # Title bar

        self.title_bar.apply_theme(
            dark_mode
        )

        # Application appearance

        self.content.setStyleSheet(f"""

            QWidget#AppContent {{
                background-color: {background};
                color: {text};
                border: none;
                font-family: "Helvetica Neue";
                font-size: 13px;
            }}

            QLabel {{
                background-color: transparent;
                color: {text};
                border: none;
                font-family: "Helvetica Neue";
                font-size: 13px;
                padding: 0px;
            }}

            QTextEdit,
            QTextBrowser,
            QLineEdit,
            QPlainTextEdit {{
                background-color: {field};
                color: {text};
                border: 1px solid {border};
                border-radius: 11px;
                padding: 10px;
                font-family: "Helvetica Neue";
                font-size: 14px;
                selection-background-color: #8B5CF6;
                selection-color: white;
            }}

            QTextEdit:focus,
            QLineEdit:focus,
            QPlainTextEdit:focus {{
                border: 1px solid #8B5CF6;
            }}

            QPushButton {{
                background-color: {button};
                color: white;
                border: none;
                border-radius: 10px;
                padding: 10px 16px;
                font-family: "Helvetica Neue";
                font-size: 13px;
                font-weight: 600;
            }}

            QPushButton:hover {{
                background-color: {button_hover};
            }}

            QPushButton:pressed {{
                background-color: #4338CA;
            }}

            QPushButton:disabled {{
                background-color: {border};
                color: {secondary};
            }}

            QProgressBar {{
                background-color: {border};
                border: none;
                border-radius: 5px;
                text-align: center;
                color: {text};
            }}

            QProgressBar::chunk {{
                background-color: #8B5CF6;
                border-radius: 5px;
            }}

            QScrollBar:vertical {{
                background: transparent;
                width: 9px;
                margin: 0px;
            }}

            QScrollBar::handle:vertical {{
                background: {border};
                min-height: 30px;
                border-radius: 4px;
            }}

            QScrollBar::handle:vertical:hover {{
                background: #94A3B8;
            }}

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {{
                height: 0px;
            }}

            QScrollBar::add-page:vertical,
            QScrollBar::sub-page:vertical {{
                background: transparent;
            }}

            QScrollBar:horizontal {{
                background: transparent;
                height: 9px;
            }}

            QScrollBar::handle:horizontal {{
                background: {border};
                min-width: 30px;
                border-radius: 4px;
            }}

            QScrollBar::add-line:horizontal,
            QScrollBar::sub-line:horizontal {{
                width: 0px;
            }}

            QComboBox {{
                background-color: {field};
                color: {text};
                border: 1px solid {border};
                border-radius: 8px;
                padding: 8px;
            }}

            QListWidget,
            QTableWidget,
            QTreeWidget {{
                background-color: {field};
                color: {text};
                border: 1px solid {border};
                border-radius: 10px;
                padding: 5px;
            }}

        """)


# ==================================================
# PULSORS WINDOW MANAGER
# ==================================================

class WindowManager(QMdiArea):

    apps_changed = Signal()

    def __init__(self, parent=None):

        super().__init__(parent)

        # Keep references to active windows

        self.windows = {}

        self.dark_mode = False

        self.setObjectName(
            "PulsorsWindowManager"
        )

        self.setFrameShape(
            QFrame.Shape.NoFrame
        )

        self.setBackground(
            QBrush(
                QColor(0, 0, 0, 0)
            )
        )

        self.setStyleSheet("""

            QMdiArea#PulsorsWindowManager {
                background: transparent;
                border: none;
            }

        """)

        self.viewport().setAutoFillBackground(
            False
        )

        self.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.hide()

    # ==============================================
    # CHECK WINDOW VALIDITY
    # ==============================================

    def valid_window(self, window):

        return (
            window is not None
            and isValid(window)
            and not window.closing
        )

    # ==============================================
    # CLEAN INVALID WINDOW REFERENCES
    # ==============================================

    def cleanup_windows(self):

        invalid_names = []

        for name, window in list(
            self.windows.items()
        ):

            if not self.valid_window(window):

                invalid_names.append(name)

        for name in invalid_names:

            self.windows.pop(
                name,
                None
            )

    # ==============================================
    # OPEN APPLICATION
    # ==============================================

    def open_app(self, name, content_factory):

        self.cleanup_windows()

        # Restore an existing application

        existing = self.windows.get(name)

        if self.valid_window(existing):

            self.show()

            self.raise_()

            existing.show()

            self.setActiveSubWindow(existing)

            existing.raise_()

            self.fit_window(existing)

            self.apps_changed.emit()

            return existing

        # Remove obsolete references

        self.windows.pop(
            name,
            None
        )

        # Create application content

        content = content_factory()

        if content is None:

            raise ValueError(
                f"Could not create application: {name}"
            )

        # Create window

        window = AppWindow(
            name,
            content
        )

        # Keep Python reference before displaying

        self.windows[name] = window

        # Register window with Qt

        self.addSubWindow(window)

        # Handle closing

        window.closed.connect(
            self.remove_app
        )

        # Clean up if Qt destroys the window

        window.destroyed.connect(
            lambda obj=None, app=name, ref=window:
            self.cleanup_window(app, ref)
        )

        # Display workspace

        self.show()

        self.raise_()

        # Apply appearance

        window.apply_theme(
            self.dark_mode
        )

        # Display application

        window.show()

        self.position_window(window)

        self.setActiveSubWindow(window)

        window.raise_()

        self.apps_changed.emit()

        return window

    # ==============================================
    # SAFE WINDOW CLEANUP
    # ==============================================

    def cleanup_window(self, name, reference):

        if not isValid(self):
            return

        current = self.windows.get(name)

        # Prevent an old window from removing
        # a newly opened replacement

        if current is reference:

            self.windows.pop(
                name,
                None
            )

            self.check_visible_windows()

            self.apps_changed.emit()

    # ==============================================
    # REMOVE APPLICATION
    # ==============================================

    def remove_app(self, name):

        window = self.windows.pop(
            name,
            None
        )

        if window is not None and isValid(window):

            window.hide()

            # Delete safely after the current
            # Qt event has finished

            window.deleteLater()

        self.check_visible_windows()

        self.apps_changed.emit()

    # ==============================================
    # POSITION NEW WINDOWS
    # ==============================================

    def position_window(self, window):

        if not self.valid_window(window):
            return

        area_width = self.viewport().width()

        area_height = self.viewport().height()

        if area_width <= 0 or area_height <= 0:
            return

        width = min(
            window.width(),
            area_width
        )

        height = min(
            window.height(),
            area_height
        )

        window.resize(
            width,
            height
        )

        # Cascade newly opened windows

        offset = (
            (len(self.windows) - 1) % 5
        ) * 25

        x = (
            area_width - window.width()
        ) // 2 + offset

        y = (
            area_height - window.height()
        ) // 2 + offset

        x = max(
            0,
            min(
                x,
                area_width - window.width()
            )
        )

        y = max(
            0,
            min(
                y,
                area_height - window.height()
            )
        )

        window.move(
            x,
            y
        )

    # ==============================================
    # KEEP WINDOWS INSIDE WORKSPACE
    # ==============================================

    def fit_window(self, window):

        if not self.valid_window(window):
            return

        area_width = self.viewport().width()

        area_height = self.viewport().height()

        if area_width <= 0 or area_height <= 0:
            return

        if window.maximized:

            window.setGeometry(
                self.viewport().rect()
            )

            return

        width = min(
            window.width(),
            area_width
        )

        height = min(
            window.height(),
            area_height
        )

        window.resize(
            width,
            height
        )

        x = max(
            0,
            min(
                window.x(),
                area_width - window.width()
            )
        )

        y = max(
            0,
            min(
                window.y(),
                area_height - window.height()
            )
        )

        window.move(
            x,
            y
        )

    # ==============================================
    # MINIMIZE ALL APPLICATIONS
    # ==============================================

    def minimize_all(self):

        self.cleanup_windows()

        for window in list(
            self.windows.values()
        ):

            if self.valid_window(window):

                window.hide()

        self.hide()

        self.apps_changed.emit()

    # ==============================================
    # CHECK VISIBLE WINDOWS
    # ==============================================

    def check_visible_windows(self):

        visible = any(

            self.valid_window(window)
            and not window.isHidden()

            for window in list(
                self.windows.values()
            )

        )

        if not visible:

            self.hide()

    # ==============================================
    # CHECK RUNNING APPLICATIONS
    # ==============================================

    def is_running(self, name):

        window = self.windows.get(name)

        return self.valid_window(window)

    # ==============================================
    # UPDATE APPLICATION THEMES
    # ==============================================

    def apply_theme(self, dark_mode):

        self.dark_mode = dark_mode

        self.cleanup_windows()

        for window in list(
            self.windows.values()
        ):

            if self.valid_window(window):

                window.apply_theme(
                    dark_mode
                )

    # ==============================================
    # HANDLE DESKTOP RESIZING
    # ==============================================

    def resizeEvent(self, event):

        super().resizeEvent(event)

        if not hasattr(self, "windows"):
            return

        for window in list(
            self.windows.values()
        ):

            if (
                self.valid_window(window)
                and not window.isHidden()
            ):

                self.fit_window(window)