import sys

from PySide6.QtWidgets import QApplication

from PySide6.QtCore import QTimer

from shiboken6 import isValid

from desktop import Desktop

from scheduler.scheduler import Scheduler

from components.activity_monitor import ActivityMonitor

from recording_lab import Laboratory

from applications.background import (
    BackgroundApp,
    PROFILES
)

from applications.code_editor import (
    CodeEditor,
    BUILD
)


# ==================================================
# PULSORS OPERATING SYSTEM SIMULATOR
# ==================================================

class Pulsors(Desktop):

    def __init__(self):

        super().__init__()

        # ==========================================
        # CPU SCHEDULER
        # ==========================================

        self.scheduler = Scheduler()

        # Track running applications

        self.known_apps = set()

        # ==========================================
        # INTERACTIVE APPLICATION PROFILES
        # ==========================================

        self.workloads = {

            "Browser": (2, 8),

            "Notes": (2, 4),

            "Music": (2, 3),

            "Code Editor": (2, 10)

        }

        # ==========================================
        # BACKGROUND APPLICATIONS
        # ==========================================

        self.background_apps = tuple(

            PROFILES.keys()

        )

        # ==========================================
        # SIMULATION SPEED
        # ==========================================

        self.cpu_speed = "1x"

        self.speed_options = {

            "0.5x": 2000,

            "1x": 1000,

            "2x": 500,

            "4x": 250,

            "8x": 125

        }

        # ==========================================
        # CPU TIMER
        # ==========================================

        self.cpu_timer = QTimer(self)

        self.cpu_timer.setInterval(
            1000
        )

        self.cpu_timer.timeout.connect(
            self.cpu_tick
        )

        # ==========================================
        # APPLICATION MANAGEMENT
        # ==========================================

        self.window_manager.apps_changed.connect(
            self.sync_applications
        )

        # ==========================================
        # START PULSORS
        # ==========================================

        self.load_startup_tasks()

        self.cpu_timer.start()

    # ==============================================
    # SYSTEM STARTUP PROCESSES
    # ==============================================

    def load_startup_tasks(self):

        self.scheduler.add(

            "System Service",

            1,

            3

        )

        self.scheduler.add(

            "Startup Check",

            1,

            2

        )

        self.scheduler.add(

            "Background Service",

            3,

            18

        )

        self.scheduler.event = (

            "Pulsors startup tasks created."

        )

    # ==============================================
    # CREATE APPLICATION WINDOWS
    # ==============================================

    def create_placeholder(self, name):

        # Activity Monitor

        if name == "Activity Monitor":

            return ActivityMonitor(self)

        # Manual Scheduling Laboratory

        if name == "Laboratory":

            return Laboratory()

        # Code Editor

        if name == "Code Editor":

            return CodeEditor(self)

        # Background applications

        if name in self.background_apps:

            return BackgroundApp(

                self,

                name

            )

        # Other applications

        return super().create_placeholder(
            name
        )

    # ==============================================
    # ACCESS APPLICATION CONTENT
    # ==============================================

    def get_application(self, name):

        window = self.window_manager.windows.get(
            name
        )

        if window is None:

            return None

        if not isValid(window):

            return None

        if window.closing:

            return None

        if not isValid(window.content):

            return None

        return window.content

    # ==============================================
    # SYNCHRONIZE APPLICATIONS
    # ==============================================

    def sync_applications(self):

        current_apps = {

            name

            for name in self.window_manager.windows

            if self.window_manager.is_running(name)

        }

        # Detect newly opened applications

        opened = current_apps - self.known_apps

        # Detect closed applications

        closed = self.known_apps - current_apps

        self.known_apps = current_apps

        # ==========================================
        # CLOSE APPLICATIONS
        # ==========================================

        for name in closed:

            # Cancel unfinished application workloads

            self.scheduler.cancel(name)

            # Stop audio service

            if name == "Music":

                self.scheduler.cancel(

                    "Audio Service"

                )

            # Stop compilation when editor closes

            if name == "Code Editor":

                self.scheduler.cancel(

                    BUILD

                )

            self.scheduler.event = (

                f"{name} closed."

            )

        # ==========================================
        # OPEN APPLICATIONS
        # ==========================================

        for name in opened:

            if name in self.workloads:

                queue, burst = self.workloads[name]

                previous = self.scheduler.cpu

                process = self.scheduler.add(

                    name,

                    queue,

                    burst

                )

                # Preserve preemption messages

                if (

                    previous is None

                    or previous is self.scheduler.cpu

                ):

                    self.scheduler.event = (

                        f"{name} created as "

                        f"P{process.pid} in Q{queue}."

                    )

            elif name in self.background_apps:

                self.scheduler.event = (

                    f"{name} opened. "

                    f"Select a workload to begin."

                )

            # Connect application events

            self.connect_application_events(
                name
            )

        self.refresh_monitor()

    # ==============================================
    # CONNECT APPLICATION EVENTS
    # ==============================================

    def connect_application_events(self, name):

        app = self.get_application(name)

        if app is None:

            return

        # Browser events

        if name == "Browser":

            app.go_button.clicked.connect(
                self.browser_activity
            )

            app.address.returnPressed.connect(
                self.browser_activity
            )

        # Notes events

        elif name == "Notes":

            app.editor.textChanged.connect(
                self.notes_activity
            )

        # Music events

        elif name == "Music":

            app.play_button.clicked.connect(
                self.music_activity
            )

            app.next_button.clicked.connect(
                self.music_activity
            )

            app.previous_button.clicked.connect(
                self.music_activity
            )

        # Code Editor and BackgroundApp
        # connect their own events internally

    # ==============================================
    # BROWSER ACTIVITY
    # ==============================================

    def browser_activity(self):

        browser = self.get_application(
            "Browser"
        )

        if browser is None:

            return

        if not browser.address.text().strip():

            return

        self.scheduler.add(

            "Browser",

            2,

            5

        )

        self.refresh_monitor()

    # ==============================================
    # NOTES ACTIVITY
    # ==============================================

    def notes_activity(self):

        # Avoid creating a process
        # for every character typed

        pending = any(

            process.app == "Notes"

            for process in self.scheduler.active_jobs()

        )

        if not pending:

            self.scheduler.add(

                "Notes",

                2,

                2

            )

        self.refresh_monitor()

    # ==============================================
    # CODE EDITOR ACTIVITY
    # ==============================================

    def editor_activity(self):

        # Check for existing editing tasks

        pending = any(

            process.app == "Code Editor"

            for process in self.scheduler.active_jobs()

        )

        # Create a short interactive CPU burst

        if not pending:

            self.scheduler.add(

                "Code Editor",

                2,

                2

            )

        self.refresh_monitor()

    # ==============================================
    # MUSIC ACTIVITY
    # ==============================================

    def music_activity(self):

        music = self.get_application(
            "Music"
        )

        if music is None:

            return

        if music.playing:

            pending = any(

                process.app == "Audio Service"

                for process in self.scheduler.active_jobs()

            )

            if not pending:

                self.scheduler.add(

                    "Audio Service",

                    1,

                    1

                )

        else:

            self.scheduler.cancel(

                "Audio Service"

            )

            self.scheduler.event = (

                "Audio playback paused."

            )

        self.refresh_monitor()

    # ==============================================
    # CPU CLOCK TICK
    # ==============================================

    def cpu_tick(self):

        arrivals = []

        next_time = self.scheduler.time + 1

        # ==========================================
        # PERIODIC AUDIO TASKS
        # ==========================================

        music = self.get_application(
            "Music"
        )

        if music is not None:

            if (

                music.playing

                and next_time % 5 == 0

            ):

                arrivals.append(

                    ("Audio Service", 1, 1)

                )

        # ==========================================
        # PERIODIC SYSTEM SERVICE
        # ==========================================

        if next_time % 20 == 0:

            arrivals.append(

                ("System Service", 1, 1)

            )

        # ==========================================
        # EXECUTE CPU SCHEDULER
        # ==========================================

        self.scheduler.step(
            arrivals
        )

        # Refresh applications

        self.refresh_monitor()

    # ==============================================
    # START CPU
    # ==============================================

    def start_cpu(self):

        self.cpu_timer.start()

        self.refresh_monitor()

    # ==============================================
    # PAUSE CPU
    # ==============================================

    def pause_cpu(self):

        self.cpu_timer.stop()

        self.refresh_monitor()

    # ==============================================
    # STEP CPU
    # ==============================================

    def step_cpu(self):

        self.cpu_timer.stop()

        self.cpu_tick()

    # ==============================================
    # RESET CPU SIMULATION
    # ==============================================

    def reset_cpu(self):

        # Stop simulation timer

        self.cpu_timer.stop()

        # Create fresh CPU scheduler

        self.scheduler = Scheduler()

        # Load startup tasks

        self.load_startup_tasks()

        # Recreate interactive startup workloads

        for name in self.window_manager.windows:

            if (

                name in self.workloads

                and self.window_manager.is_running(name)

            ):

                queue, burst = self.workloads[name]

                self.scheduler.add(

                    name,

                    queue,

                    burst

                )

        # Reset background applications

        for name in self.background_apps:

            application = self.get_application(
                name
            )

            if application is not None:

                application.reset()

        # Reset Code Editor compilation

        editor = self.get_application(
            "Code Editor"
        )

        if editor is not None:

            editor.reset()

        # Restore periodic audio if music is playing

        music = self.get_application(
            "Music"
        )

        if music is not None and music.playing:

            self.scheduler.add(

                "Audio Service",

                1,

                1

            )

        self.scheduler.event = (

            "Simulation reset. "

            "Press Start or Step."

        )

        self.refresh_monitor()

    # ==============================================
    # CHANGE CPU SPEED
    # ==============================================

    def change_speed(self, speed):

        if speed not in self.speed_options:

            return

        self.cpu_speed = speed

        self.cpu_timer.setInterval(

            self.speed_options[speed]

        )

    # ==============================================
    # REFRESH BACKGROUND APPLICATIONS
    # ==============================================

    def refresh_background_apps(self):

        for name in self.background_apps:

            application = self.get_application(
                name
            )

            if application is not None:

                application.refresh()

    # ==============================================
    # REFRESH CODE EDITOR
    # ==============================================

    def refresh_editor(self):

        editor = self.get_application(

            "Code Editor"

        )

        if editor is not None:

            editor.refresh()

    # ==============================================
    # REFRESH ACTIVITY MONITOR
    # ==============================================

    def refresh_monitor(self):

        monitor = self.get_application(

            "Activity Monitor"

        )

        if monitor is not None:

            monitor.refresh()

        # Update background application progress

        self.refresh_background_apps()

        # Update Code Editor compilation progress

        self.refresh_editor()


# ==================================================
# START PULSORS
# ==================================================

if __name__ == "__main__":

    app = QApplication(sys.argv)
    app.setStyleSheet("""
    QMessageBox {
        background-color: #F8FAFC;
    }

    QMessageBox QLabel {
        color: #172033;
        background-color: transparent;
        font-size: 14px;
    }

    QMessageBox QPushButton {
        background-color: #6366F1;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 24px;
        min-width: 70px;
        font-weight: bold;
    }

    QMessageBox QPushButton:hover {
        background-color: #4F46E5;
    }
""")

    app.setApplicationName(
        "Pulsors"
    )

    window = Pulsors()

    window.showMaximized()

    sys.exit(app.exec())