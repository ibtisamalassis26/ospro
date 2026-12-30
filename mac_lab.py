import csv
import time

from pathlib import Path

from datetime import datetime

from collections import defaultdict


# ==================================================
# DATA DIRECTORY
# ==================================================

DATA = Path(__file__).resolve().parent / "data"


# ==================================================
# APPLICATION CLASSIFICATION
# ==================================================

# Format:
# Application name: (Process prefix, Queue)

APPS = {

    "Music": ("M", 1),

    "Chrome": ("C", 2),

    "Finder": ("F", 2),

    "Notes": ("N", 2),

    "Backup": ("B", 3),

    "PhotosAnalysis": ("P", 3)

}


# ==================================================
# CPU ACTIVITY SNAPSHOT
# ==================================================

def snapshot():

    import psutil

    result = {}

    # Inspect running processes

    for process in psutil.process_iter():

        try:

            name = process.name()

            # Identify Chrome and helper processes

            if (

                name == "Google Chrome"

                or name.startswith(
                    "Google Chrome Helper"
                )

            ):

                app = "Chrome"

            else:

                # Selected macOS applications

                app = {

                    "Music": "Music",

                    "Finder": "Finder",

                    "Notes": "Notes",

                    "backupd": "Backup",

                    "photoanalysisd": "PhotosAnalysis"

                }.get(name)

            # Ignore applications outside our list

            if app is None:

                continue

            # Identify the process safely

            key = (

                app,

                process.pid,

                process.create_time()

            )

            # Read accumulated CPU time

            cpu = process.cpu_times()

            result[key] = (

                cpu.user + cpu.system

            )

        except (

            psutil.Error,

            OSError

        ):

            # Skip unavailable or inaccessible processes

            continue

    return result


# ==================================================
# RECORD REAL CPU ACTIVITY
# ==================================================

def record():

    DATA.mkdir(exist_ok=True)

    # Create unique filename

    filename = datetime.now().strftime(

        "pulsors-%Y%m%d-%H%M%S.csv"

    )

    path = DATA / filename

    print("\n" + "=" * 55)

    print("PULSORS CPU WORKLOAD RECORDER")

    print("=" * 55)

    print("\nRecording duration: 30 seconds")

    print("Sampling interval: 1 second")

    print("Mode: Read-only process monitoring")

    print("\nUse your MacBook normally.")

    print("You can browse in Chrome, play music,")

    print("open Finder or write in Notes.")

    print("\nRecording started...\n")

    # Initial CPU snapshot

    previous = snapshot()

    start = time.monotonic()

    last = start

    # Create CSV file

    with path.open(

        "x",

        newline="",

        encoding="utf-8"

    ) as file:

        writer = csv.writer(file)

        # CSV column headers

        writer.writerow([

            "start_ms",

            "app",

            "cpu_ms"

        ])

        # Record 30 samples

        for index in range(30):

            # Sleep until next sampling interval

            time.sleep(

                max(

                    0,

                    start + index + 1

                    - time.monotonic()

                )

            )

            # Current snapshot

            current = snapshot()

            end = time.monotonic()

            totals = defaultdict(float)

            # ======================================
            # CALCULATE CPU TIME DIFFERENCE
            # ======================================

            for key, value in current.items():

                if key in previous:

                    difference = max(

                        0,

                        value - previous[key]

                    )

                    # Convert seconds to milliseconds

                    totals[key[0]] += (

                        difference * 1000

                    )

            # ======================================
            # SAVE MEASUREMENTS
            # ======================================

            for app, milliseconds in sorted(

                totals.items()

            ):

                writer.writerow([

                    round(

                        (last - start) * 1000

                    ),

                    app,

                    round(milliseconds, 3)

                ])

            file.flush()

            # ======================================
            # DISPLAY RECORDING PROGRESS
            # ======================================

            print(

                f"Sample {index + 1:02d}/30"

            )

            if totals:

                for app, value in sorted(

                    totals.items()

                ):

                    print(

                        f"   {app:<18}"

                        f"{value:>8.2f} ms"

                    )

            else:

                print(

                    "   No selected processes available."

                )

            previous = current

            last = end

    # Recording finished

    print("\n" + "=" * 55)

    print("Recording completed.")

    print("=" * 55)

    print("\nSaved recording:")

    print(path)

    print("\nOpen Pulsors Laboratory")

    print("and click Import Mac Recording.")


# ==================================================
# CONVERT RECORDED CPU DATA INTO SIMULATION TASKS
# ==================================================

def load_rows(path):

    # Total observed CPU milliseconds

    totals = defaultdict(float)

    # Previously assigned simulation units

    assigned = defaultdict(int)

    # Final laboratory inputs

    rows = []

    # One simulated CPU unit = 50 ms

    unit_ms = 50

    # ==============================================
    # READ CSV
    # ==============================================

    with path.open(

        newline="",

        encoding="utf-8-sig"

    ) as file:

        reader = csv.DictReader(file)

        expected_columns = [

            "start_ms",

            "app",

            "cpu_ms"

        ]

        if reader.fieldnames != expected_columns:

            raise ValueError(

                "Please select a valid Pulsors "
                "CPU recording."

            )

        previous_time = -1

        # ==========================================
        # PROCESS RECORDING SAMPLES
        # ==========================================

        for index, row in enumerate(reader):

            app = row["app"]

            arrival_ms = int(
                row["start_ms"]
            )

            cpu_ms = float(
                row["cpu_ms"]
            )

            # Validate imported recording

            if (

                index >= 180

                or app not in APPS

                or arrival_ms < previous_time

                or arrival_ms < 0

                or arrival_ms > 49950

                or not 0 <= cpu_ms <= 100000

            ):

                raise ValueError(

                    "Invalid sample or recording "
                    "exceeds supported limits."

                )

            previous_time = arrival_ms

            # Accumulate measured CPU activity

            totals[app] += cpu_ms

            # Convert accumulated CPU time
            # into simulated units

            units = int(

                totals[app] / unit_ms + 0.5

            )

            # Only create the newly required work

            burst = units - assigned[app]

            if burst > 0:

                prefix, queue = APPS[app]

                # Generate unique process ID

                pid = f"{prefix}{index + 1}"

                # Convert recording time to
                # simulated arrival time

                arrival = arrival_ms // unit_ms

                rows.append((

                    pid,

                    arrival,

                    burst,

                    queue

                ))

                assigned[app] = units

    # ==============================================
    # VALIDATE GENERATED WORKLOAD
    # ==============================================

    if not rows:

        raise ValueError(

            "Too little CPU activity was recorded. "
            "Try browsing in Chrome during recording."

        )

    if sum(assigned.values()) > 2000:

        raise ValueError(

            "The recording exceeds 2000 simulated "
            "CPU units. Try a lighter workload."

        )

    return rows


# ==================================================
# STANDALONE RECORDING MODE
# ==================================================

if __name__ == "__main__":

    try:

        record()

    except KeyboardInterrupt:

        print("\nRecording stopped by user.")

    except ModuleNotFoundError:

        print("\nPlease install psutil using:")

        print("python -m pip install psutil")

    except OSError as error:

        print(

            f"\nRecording error: {error}"

        )


# ==================================================
# PULSORS LABORATORY INTEGRATION
# ==================================================

else:

    from applications.graphs import (

        Laboratory as GraphLaboratory

    )

    from PySide6.QtWidgets import (

        QPushButton,

        QFileDialog,

        QMessageBox

    )

    from PySide6.QtCore import Qt

    class Laboratory(GraphLaboratory):

        def __init__(self):

            # Load existing laboratory,
            # comparisons and graphs

            super().__init__()

            # ======================================
            # IMPORT RECORDING BUTTON
            # ======================================

            self.import_button = QPushButton(

                "Import Mac Recording"

            )

            self.import_button.setCursor(

                Qt.CursorShape.PointingHandCursor

            )

            self.import_button.setToolTip(

                "Import a CPU activity recording "
                "generated by mac_lab.py"

            )

            self.import_button.setStyleSheet("""

                QPushButton {

                    background-color: #2563EB;

                    color: white;

                    border: none;

                    border-radius: 9px;

                    padding: 9px 16px;

                    font-size: 13px;

                    font-weight: bold;

                }

                QPushButton:hover {

                    background-color: #1D4ED8;

                }

                QPushButton:pressed {

                    background-color: #1E40AF;

                }

            """)

            self.import_button.clicked.connect(

                self.import_mac

            )

            # Insert button above Laboratory tabs

            self.layout().insertWidget(

                0,

                self.import_button

            )

        # ==========================================
        # IMPORT MAC RECORDING
        # ==========================================

        def import_mac(self):

            # Pause current laboratory simulation

            self.pause()

            DATA.mkdir(exist_ok=True)

            # Select recorded CSV

            filename, _ = QFileDialog.getOpenFileName(

                self,

                "Choose CPU Recording",

                str(DATA),

                "CSV Files (*.csv)"

            )

            if not filename:

                return

            # ======================================
            # LOAD RECORDED DATA
            # ======================================

            try:

                rows = load_rows(

                    Path(filename)

                )

            except (

                OSError,

                ValueError,

                TypeError,

                csv.Error

            ) as error:

                QMessageBox.warning(

                    self,

                    "Import Error",

                    str(error)

                )

                return

            # ======================================
            # CALCULATE IMPORT SUMMARY
            # ======================================

            total_burst = sum(

                row[2] for row in rows

            )

            q1_count = sum(

                1 for row in rows

                if row[3] == 1

            )

            q2_count = sum(

                1 for row in rows

                if row[3] == 2

            )

            q3_count = sum(

                1 for row in rows

                if row[3] == 3

            )

            # ======================================
            # CONFIRM IMPORT
            # ======================================

            message = (

                f"Recording: {Path(filename).name}\n\n"

                f"Generated CPU tasks: {len(rows)}\n"

                f"Total CPU units: {total_burst}\n\n"

                f"Q1 tasks: {q1_count}\n"

                f"Q2 tasks: {q2_count}\n"

                f"Q3 tasks: {q3_count}\n\n"

                "Replace current Laboratory inputs?"

            )

            answer = QMessageBox.question(

                self,

                "Import CPU Workload",

                message

            )

            if answer != QMessageBox.StandardButton.Yes:

                return

            # ======================================
            # LOAD INTO SCHEDULER
            # ======================================

            self.rows = rows

            self.reset()

            QMessageBox.information(

                self,

                "Recording Imported",

                f"{len(rows)} CPU tasks imported.\n\n"

                "Process prefixes:\n"

                "M = Music\n"

                "C = Chrome\n"

                "F = Finder\n"

                "N = Notes\n"

                "B = Backup\n"

                "P = Photos Analysis\n\n"

                "One simulation unit represents "
                "50 milliseconds.\n\n"

                "Click Compare Both to analyze "
                "the recorded workload."

            )