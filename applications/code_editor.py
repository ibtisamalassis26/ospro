import keyword
import re

from PySide6.QtCore import (
    Qt,
    QSettings
)

from PySide6.QtGui import (
    QSyntaxHighlighter,
    QColor
)

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QPlainTextEdit,
    QProgressBar
)


# ==================================================
# APPLICATION CONFIGURATION
# ==================================================

BUILD = "Python Build"


# Default example program

SAMPLE = """# Pulsors Code Editor
# CPU Scheduling Example

def waiting_time(arrival, burst, finish):

    return finish - arrival - burst


arrival = 2
burst = 7
completion = 30

waiting = waiting_time(
    arrival,
    burst,
    completion
)

print("Waiting Time:", waiting)
"""


# ==================================================
# PYTHON SYNTAX HIGHLIGHTING
# ==================================================

class Highlight(QSyntaxHighlighter):

    def highlightBlock(self, text):

        # Identify comments, strings,
        # numbers and Python keywords

        pattern = (
            r"""#.*|"[^"]*"|'[^']*'|\b\w+\b"""
        )

        for match in re.finditer(pattern, text):

            word = match.group()

            # Comments

            if word.startswith("#"):

                color = "#8291A6"

            # Strings

            elif word[0] in "'\"":

                color = "#059669"

            # Python keywords

            elif keyword.iskeyword(word):

                color = "#9764E8"

            # Numbers

            elif word.isdigit():

                color = "#3985DC"

            # Common built-in functions

            elif word in [

                "print",

                "range",

                "len",

                "int",

                "float",

                "str",

                "sum",

                "max",

                "min",

                "input",

                "list",

                "dict",

                "enumerate"

            ]:

                color = "#3985DC"

            else:

                continue

            # Qt uses UTF-16 character offsets

            start = len(

                text[:match.start()].encode(
                    "utf-16-le"
                )

            ) // 2

            length = len(

                word.encode(
                    "utf-16-le"
                )

            ) // 2

            self.setFormat(

                start,

                length,

                QColor(color)

            )


# ==================================================
# PULSORS CODE EDITOR
# ==================================================

class CodeEditor(QWidget):

    def __init__(self, host):

        super().__init__()

        # Reference to Pulsors

        self.host = host

        # Current compilation task

        self.job = None

        # Store syntax check result

        self.result = ""

        # Local code storage

        self.saved = QSettings(

            "Pulsors",

            "Editor"

        )

        self.create_interface()

        self.reset()

        self.update_position()

    # ==============================================
    # CREATE INTERFACE
    # ==============================================

    def create_interface(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            15, 12, 15, 12
        )

        layout.setSpacing(8)

        # ==========================================
        # TOP TOOLBAR
        # ==========================================

        toolbar = QHBoxLayout()

        toolbar.setSpacing(8)

        self.filename = QLabel(

            "<b>scratch.py</b>"

        )

        toolbar.addWidget(
            self.filename
        )

        toolbar.addStretch()

        # Save button

        self.save = QPushButton(
            "Save"
        )

        # Build button

        self.build = QPushButton(
            "Build"
        )

        # Cancel button

        self.stop = QPushButton(
            "Cancel"
        )

        for button in [

            self.save,

            self.build,

            self.stop

        ]:

            button.setCursor(

                Qt.CursorShape.PointingHandCursor

            )

            toolbar.addWidget(button)

        # Build button styling

        self.build.setStyleSheet("""

            QPushButton {

                background-color: #059669;

                color: white;

                border: none;

                border-radius: 9px;

                padding: 9px 18px;

                font-weight: bold;

            }

            QPushButton:hover {

                background-color: #047857;

            }

            QPushButton:disabled {

                background-color: #94A3B8;

                color: #E2E8F0;

            }

        """)

        # Cancel button styling

        self.stop.setStyleSheet("""

            QPushButton {

                background-color: #EF4444;

                color: white;

                border: none;

                border-radius: 9px;

                padding: 9px 16px;

            }

            QPushButton:hover {

                background-color: #DC2626;

            }

            QPushButton:disabled {

                background-color: #CBD5E1;

                color: #64748B;

            }

        """)

        layout.addLayout(toolbar)

        # ==========================================
        # CODE EDITING AREA
        # ==========================================

        self.code = QPlainTextEdit()

        self.code.setPlaceholderText(

            "Write Python code here..."

        )

        self.code.setStyleSheet("""

            QPlainTextEdit {

                font-family: Menlo, monospace;

                font-size: 13px;

            }

        """)

        self.code.setTabStopDistance(
            34
        )

        self.code.setLineWrapMode(

            QPlainTextEdit.LineWrapMode.NoWrap

        )

        # Restore saved code

        saved_code = self.saved.value(

            "draft",

            SAMPLE,

            type=str

        )

        self.code.setPlainText(
            saved_code
        )

        # Activate syntax highlighting

        self.highlight = Highlight(

            self.code.document()

        )

        layout.addWidget(

            self.code,

            1

        )

        # ==========================================
        # EDITOR INFORMATION
        # ==========================================

        editor_info = QHBoxLayout()

        self.position = QLabel()

        editor_info.addWidget(
            self.position
        )

        editor_info.addStretch()

        self.language = QLabel(

            "Python  •  UTF-8"

        )

        editor_info.addWidget(
            self.language
        )

        layout.addLayout(
            editor_info
        )

        # ==========================================
        # CPU SCHEDULING INFORMATION
        # ==========================================

        self.info = QLabel()

        self.info.setWordWrap(True)

        self.info.setStyleSheet("""

            QLabel {

                background-color: #E0E7FF;

                color: #3730A3;

                border-radius: 8px;

                padding: 7px;

                font-size: 12px;

                font-weight: bold;

            }

        """)

        layout.addWidget(
            self.info
        )

        # ==========================================
        # COMPILATION PROGRESS
        # ==========================================

        self.bar = QProgressBar()

        self.bar.setTextVisible(False)

        self.bar.setFixedHeight(10)

        self.bar.setStyleSheet("""

            QProgressBar {

                background-color:
                    rgba(148, 163, 184, 60);

                border: none;

                border-radius: 5px;

            }

            QProgressBar::chunk {

                background-color: #8B5CF6;

                border-radius: 5px;

            }

        """)

        layout.addWidget(
            self.bar
        )

        # ==========================================
        # BUILD OUTPUT
        # ==========================================

        output_title = QLabel(

            "<b>Build Output</b>"

        )

        layout.addWidget(
            output_title
        )

        self.output = QLabel()

        self.output.setTextFormat(

            Qt.TextFormat.PlainText

        )

        self.output.setWordWrap(True)

        self.output.setMinimumHeight(
            38
        )

        self.output.setTextInteractionFlags(

            Qt.TextInteractionFlag.TextSelectableByMouse

        )

        layout.addWidget(
            self.output
        )

        # ==========================================
        # CONNECT BUTTONS
        # ==========================================

        self.save.clicked.connect(
            self.save_code
        )

        self.build.clicked.connect(
            self.submit
        )

        self.stop.clicked.connect(
            self.cancel
        )

        self.code.textChanged.connect(
            self.changed
        )

        self.code.cursorPositionChanged.connect(
            self.update_position
        )

    # ==============================================
    # UPDATE LINE AND COLUMN INFORMATION
    # ==============================================

    def update_position(self):

        cursor = self.code.textCursor()

        line = cursor.blockNumber() + 1

        column = cursor.positionInBlock() + 1

        total_lines = self.code.blockCount()

        self.position.setText(

            f"Ln {line}, Col {column}"

            f"    |    {total_lines} lines"

        )

    # ==============================================
    # SAVE CODE LOCALLY
    # ==============================================

    def save_code(self):

        content = self.code.toPlainText()

        self.saved.setValue(

            "draft",

            content

        )

        self.saved.sync()

        if self.saved.status() == QSettings.Status.NoError:

            self.save.setText(
                "Saved"
            )

            self.filename.setText(
                "<b>scratch.py</b>"
            )

            # Generate simulated saving workload

            self.host.scheduler.add(

                "Code Editor",

                2,

                2

            )

            self.host.refresh_monitor()

        else:

            self.save.setText(
                "Retry"
            )

            self.output.setText(

                "Unable to save the draft."

            )

    # ==============================================
    # DETECT CODE EDITING
    # ==============================================

    def changed(self):

        self.save.setText(
            "Save"
        )

        self.filename.setText(

            "<b>scratch.py •</b>"

        )

        self.update_position()

        # Clear old build results when source changes

        if self.job is None:

            self.output.setText(

                "Code edited. Click Build to check syntax."

            )

            self.bar.setValue(0)

            self.info.setText(

                "Editing • Q2 Round Robin (4)"

            )

        # Generate CPU activity

        self.host.editor_activity()

    # ==============================================
    # SUBMIT COMPILATION TASK
    # ==============================================

    def submit(self):

        # Prevent duplicate compilation tasks

        if self.job is not None:

            return

        source = self.code.toPlainText()

        # Check for empty editor

        if not source.strip():

            self.output.setText(

                "Please enter Python code first."

            )

            return

        # Keep the educational editor lightweight

        if len(source) > 10000:

            self.output.setText(

                "Please use up to 10,000 characters "
                "for this simulation."

            )

            return

        # ==========================================
        # PYTHON SYNTAX CHECK
        # ==========================================

        try:

            # Compile checks Python syntax.
            # The resulting code is never executed.

            compile(

                source,

                "scratch.py",

                "exec",

                dont_inherit=True

            )

            self.result = (

                "Build successful. "
                "Python syntax is valid. "
                "No code was executed."

            )

        except SyntaxError as error:

            self.result = (

                f"Syntax error at line {error.lineno}, "

                f"column {error.offset}: "

                f"{error.msg}"

            )

        except (

            ValueError,

            OverflowError,

            RecursionError,

            UnicodeError

        ) as error:

            self.result = str(error)

        # ==========================================
        # ESTIMATE SIMULATED CPU WORKLOAD
        # ==========================================

        number_of_lines = len(

            source.splitlines()

        )

        # Synthetic workload model

        burst = 6 + min(

            34,

            number_of_lines

        )

        # ==========================================
        # CREATE Q3 BACKGROUND COMPILATION
        # ==========================================

        self.job = self.host.scheduler.add(

            BUILD,

            3,

            burst

        )

        self.host.scheduler.event = (

            f"Python Build submitted as "

            f"P{self.job.pid} in Q3."

        )

        # Lock editing during compilation

        self.code.setReadOnly(True)

        self.build.setEnabled(False)

        self.save.setEnabled(False)

        self.stop.setEnabled(True)

        self.output.setText(

            "Simulating compilation. "
            "You can minimize this window."

        )

        self.host.refresh_monitor()

    # ==============================================
    # UNLOCK EDITOR
    # ==============================================

    def unlock(self):

        self.job = None

        self.code.setReadOnly(False)

        self.build.setEnabled(True)

        self.save.setEnabled(True)

        self.stop.setEnabled(False)

    # ==============================================
    # RESET COMPILATION
    # ==============================================

    def reset(self):

        self.unlock()

        self.bar.setRange(
            0,
            100
        )

        self.bar.setValue(0)

        self.info.setText(

            "Editing • Q2 Round Robin    |    "
            "Build • Q3 FCFS"

        )

        self.output.setText(

            "Ready. Build checks Python syntax. "
            "Save stores one local draft."

        )

    # ==============================================
    # CANCEL COMPILATION
    # ==============================================

    def cancel(self):

        if self.job is None:

            return

        # Remove compilation from scheduler

        self.host.scheduler.cancel(
            BUILD
        )

        self.host.scheduler.event = (

            "Python Build cancelled."

        )

        self.reset()

        self.output.setText(

            "Build cancelled."

        )

        self.host.refresh_monitor()

    # ==============================================
    # REFRESH COMPILATION STATUS
    # ==============================================

    def refresh(self):

        process = self.job

        if process is None:

            return

        # CPU units consumed

        used = (

            process.burst

            - process.remaining

        )

        # Percentage completed

        percentage = int(

            100 * used / process.burst

        )

        self.bar.setRange(

            0,

            process.burst

        )

        self.bar.setValue(
            used
        )

        # ==========================================
        # COMPILATION COMPLETED
        # ==========================================

        if process.end is not None:

            waiting = (

                process.end

                - process.arrival

                - process.burst

            )

            state = (

                f"Completed • Waiting: {waiting}"

            )

            self.output.setText(
                self.result
            )

            self.unlock()

        # ==========================================
        # SIMULATION PAUSED
        # ==========================================

        elif not self.host.cpu_timer.isActive():

            state = "Simulation paused"

        # ==========================================
        # COMPILATION EXECUTING
        # ==========================================

        elif self.host.scheduler.cpu is process:

            state = "Building"

        # ==========================================
        # COMPILATION WAITING
        # ==========================================

        else:

            state = "Waiting for CPU"

        # Update scheduling information

        self.info.setText(

            f"P{process.pid} • Q3 • "

            f"{state} • "

            f"{used}/{process.burst} CPU units • "

            f"{percentage}%"

        )