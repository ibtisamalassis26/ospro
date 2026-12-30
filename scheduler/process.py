from dataclasses import dataclass


@dataclass
class Job:

    pid: int
    app: str
    queue: int
    burst: int
    arrival: int
    remaining: int

    start: int | None = None
    end: int | None = None

    @property
    def algorithm(self):

        algorithms = {
            1: "RR (2)",
            2: "RR (4)",
            3: "FCFS"
        }

        return algorithms[self.queue]

    @property
    def turnaround_time(self):

        if self.end is None:
            return None

        return self.end - self.arrival

    @property
    def waiting_time(self):

        if self.end is None:
            return None

        return self.turnaround_time - self.burst

    @property
    def response_time(self):

        if self.start is None:
            return None

        return self.start - self.arrival