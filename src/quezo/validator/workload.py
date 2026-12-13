from quezo.models.process import Process
from quezo.models.workload import Workload


def validate_workload(processes: tuple[Process, ...]) -> Workload:
    """Validate process-level and workload-wide invariants."""
    return Workload(processes=processes)
