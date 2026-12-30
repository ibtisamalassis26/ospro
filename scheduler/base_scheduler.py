from collections import deque

from scheduler.process import Job


class Scheduler:

    def __init__(self):

        self.time = 0
        self.busy = 0
        self.count = 0
        self.done = 0

        self.wait = 0
        self.turn = 0
        self.response = 0

        self.ready = {
            1: deque(),
            2: deque(),
            3: deque()
        }

        self.cpu = None

        self.left = 0

        self.history = deque(maxlen=80)

        self.finished = deque(maxlen=12)

        self.event = "Scheduler ready"

    # ==========================================
    # CREATE PROCESS
    # ==========================================

    def add(self, app, q, burst):

        if q not in self.ready:

            raise ValueError(
                "Invalid queue number"
            )

        if type(burst) is not int or burst < 1:

            raise ValueError(
                "Invalid burst time"
            )

        self.count += 1

        process = Job(
            self.count,
            app,
            q,
            burst,
            self.time,
            burst
        )

        self.ready[q].append(process)

        self.dispatch()

        return process

    # ==========================================
    # CPU DISPATCHER
    # ==========================================

    def dispatch(self):

        q = next(
            (
                number
                for number in (1, 2, 3)
                if self.ready[number]
            ),
            None
        )

        if q is None:
            return

        if self.cpu is not None:

            if self.cpu.queue <= q:
                return

            self.event = (
                f"{self.cpu.app} interrupted by "
                f"{self.ready[q][0].app}"
            )

            self.ready[
                self.cpu.queue
            ].appendleft(self.cpu)

        self.cpu = self.ready[q].popleft()

        self.left = {
            1: 2,
            2: 4,
            3: self.cpu.remaining
        }[q]

    # ==========================================
    # CANCEL PROCESS
    # ==========================================

    def cancel(self, app):

        for q, line in self.ready.items():

            self.ready[q] = deque(
                process
                for process in line
                if process.app != app
            )

        if self.cpu and self.cpu.app == app:

            self.cpu = None

            self.left = 0

        self.dispatch()

    # ==========================================
    # EXECUTE ONE CPU TIME UNIT
    # ==========================================

    def step(self, arrivals=()):

        p = self.cpu

        self.history.append(p)

        if p is not None:

            if p.start is None:

                p.start = self.time

            self.busy += 1

            self.left -= 1

            p.remaining -= 1

        self.time += 1

        expired = None

        # Process completed

        if p and p.remaining == 0:

            p.end = self.time

            self.done += 1

            self.turn += (
                p.end - p.arrival
            )

            self.wait += (
                p.end - p.arrival - p.burst
            )

            self.response += (
                p.start - p.arrival
            )

            self.finished.appendleft(p)

            self.event = (
                f"{p.app} finished at "
                f"time {self.time}"
            )

            self.cpu = None

        # Quantum expired

        elif p and self.left == 0:

            expired = p

            self.cpu = None

            self.event = (
                f"{p.app} completed its quantum"
            )

        # Admit new arrivals

        for args in arrivals:

            self.add(*args)

        # Return unfinished process
        # to its ready queue

        if expired is not None:

            self.ready[
                expired.queue
            ].append(expired)

        self.dispatch()

    # ==========================================
    # PERFORMANCE CALCULATIONS
    # ==========================================

    def cpu_utilization(self):

        if self.time == 0:
            return 0

        return (
            self.busy / self.time
        ) * 100

    def average_waiting(self):

        if self.done == 0:
            return 0

        return self.wait / self.done

    def average_turnaround(self):

        if self.done == 0:
            return 0

        return self.turn / self.done

    def average_response(self):

        if self.done == 0:
            return 0

        return self.response / self.done

    # ==========================================
    # ACTIVE PROCESSES
    # ==========================================

    def active_jobs(self):

        jobs = []

        if self.cpu is not None:

            jobs.append(self.cpu)

        for q in (1, 2, 3):

            jobs.extend(self.ready[q])

        return jobs

    # ==========================================
    # PROCESS STATE
    # ==========================================

    def get_state(self, process):

        if process.end is not None:

            return "Completed"

        if process is self.cpu:

            return "Running"

        return "Ready"

    # ==========================================
    # CHECK IDLE CPU
    # ==========================================

    def is_idle(self):

        return (
            self.cpu is None
            and not any(self.ready.values())
        )