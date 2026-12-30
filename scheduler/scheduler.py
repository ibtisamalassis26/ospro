from scheduler.base_scheduler import (
    Scheduler as BaseScheduler
)


# ==================================================
# PULSORS ENHANCED CPU SCHEDULER
# ==================================================

class Scheduler(BaseScheduler):

    # Starvation warning threshold
    # Measured in simulated CPU time units

    LIMIT = 20

    def __init__(self):

        # Initialize original MLQ scheduler

        super().__init__()

        # ==========================================
        # CONTEXT SWITCH STATISTICS
        # ==========================================

        self.switches = 0

        self.last_switch = ""

        # ==========================================
        # STARVATION STATISTICS
        # ==========================================

        self.alerts = 0

        self.peak = 0

        self.last_alert = ""

    # ==============================================
    # EXECUTE ONE CPU TIME UNIT
    # ==============================================

    def step(self, arrivals=()):

        # Currently selected process

        current = self.cpu

        # Previously executing process

        previous = (

            self.history[-1]

            if self.history

            else None

        )

        # ==========================================
        # CONTEXT SWITCH DETECTION
        # ==========================================

        if (

            current is not None

            and previous is not None

            and current.pid != previous.pid

        ):

            self.switches += 1

            self.last_switch = (

                f"t={self.time}  "

                f"{previous.app} (PID {previous.pid})"

                f" → "

                f"{current.app} (PID {current.pid})"

            )

        # ==========================================
        # RESET CONTINUOUS WAITING TIME
        # ==========================================

        # A running process is receiving CPU time,
        # so its continuous waiting period ends.

        if current is not None:

            current.streak = 0

        # ==========================================
        # STARVATION RISK DETECTION
        # ==========================================

        for queue in self.ready.values():

            for process in queue:

                # Increase uninterrupted waiting time

                process.streak = (

                    getattr(process, "streak", 0)

                    + 1

                )

                # Record longest continuous wait

                self.peak = max(

                    self.peak,

                    process.streak

                )

                # Trigger exactly one alert
                # per continuous waiting period

                if process.streak == self.LIMIT:

                    self.alerts += 1

                    self.last_alert = (

                        f"t={self.time + 1}  "

                        f"{process.app} "

                        f"(Q{process.queue})"

                    )

        # ==========================================
        # EXECUTE ORIGINAL MLQ SCHEDULER
        # ==========================================

        super().step(arrivals)

    # ==============================================
    # GET PROCESSES AT RISK OF STARVATION
    # ==============================================

    def at_risk(self):

        processes = [

            process

            for queue in self.ready.values()

            for process in queue

            if getattr(

                process,

                "streak",

                0

            ) >= self.LIMIT

        ]

        return processes

    # ==============================================
    # GET INDIVIDUAL CONTINUOUS WAIT
    # ==============================================

    def continuous_wait(self, process):

        if process is self.cpu:

            return 0

        if process.end is not None:

            return 0

        return getattr(

            process,

            "streak",

            0

        )

    # ==============================================
    # GET CONTEXT SWITCH COUNT
    # ==============================================

    def context_switch_count(self):

        return self.switches

    # ==============================================
    # GET STARVATION ALERT COUNT
    # ==============================================

    def starvation_count(self):

        return self.alerts

    # ==============================================
    # GET LONGEST CONTINUOUS WAIT
    # ==============================================

    def maximum_wait(self):

        return self.peak


# ==================================================
# AUTOMATED SCHEDULER TESTS
# ==================================================

if __name__ == "__main__":

    print("\nPULSORS ENHANCED SCHEDULER TEST")

    print("=" * 55)

    # ==========================================
    # TEST 1 — ORIGINAL MLQ EXAMPLE
    # ==========================================

    scheduler = Scheduler()

    scheduler.add("P1", 2, 8)

    arrivals = {

        1: [("P2", 2, 6)],

        2: [("P5", 3, 7)],

        3: [("P3", 1, 5)],

        4: [("P4", 1, 4)],

        5: [("P6", 3, 3)]

    }

    for _ in range(33):

        next_time = scheduler.time + 1

        scheduler.step(

            arrivals.get(next_time, [])

        )

    print("\nTest 1: Original MLQ Example")

    print("-" * 55)

    print(
        "Context Switches:",
        scheduler.switches
    )

    print(
        "Starvation Alerts:",
        scheduler.alerts
    )

    print(
        "Longest Continuous Wait:",
        scheduler.peak
    )

    print(
        "Average Waiting Time:",
        round(scheduler.average_waiting(), 2)
    )

    print(
        "Average Turnaround Time:",
        round(scheduler.average_turnaround(), 2)
    )

    print(
        "Average Response Time:",
        round(scheduler.average_response(), 2)
    )

    assert scheduler.switches == 11

    assert scheduler.alerts == 2

    assert scheduler.peak == 25

    assert scheduler.done == 6

    assert round(
        scheduler.average_waiting(), 2
    ) == 13.67

    print("Test 1 passed.")

    # ==========================================
    # TEST 2 — SAME PROCESS REPEATED
    # ==========================================

    scheduler = Scheduler()

    scheduler.add("P1", 1, 10)

    for _ in range(10):

        scheduler.step()

    print("\nTest 2: Same Process Repeated")

    print("-" * 55)

    print(
        "Context Switches:",
        scheduler.switches
    )

    assert scheduler.switches == 0

    print("Test 2 passed.")

    # ==========================================
    # TEST 3 — STARVATION RISK
    # ==========================================

    scheduler = Scheduler()

    scheduler.add("High Priority", 1, 40)

    scheduler.add("Background", 3, 5)

    for _ in range(25):

        scheduler.step()

    print("\nTest 3: Starvation Risk")

    print("-" * 55)

    print(
        "Active Warnings:",
        len(scheduler.at_risk())
    )

    print(
        "Starvation Alerts:",
        scheduler.alerts
    )

    print(
        "Longest Wait:",
        scheduler.peak
    )

    assert scheduler.alerts == 1

    assert scheduler.peak == 25

    assert len(scheduler.at_risk()) == 1

    print("Test 3 passed.")

    # ==========================================
    # TEST 4 — RECOVERY FROM LONG WAIT
    # ==========================================

    for _ in range(20):

        scheduler.step()

    assert len(scheduler.at_risk()) == 0

    assert scheduler.alerts == 1

    assert scheduler.switches == 1

    print("\nTest 4: Recovery passed.")

    print("\n" + "=" * 55)

    print("All scheduling checks passed.")

    print("=" * 55)