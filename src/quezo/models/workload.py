from dataclasses import dataclass

from quezo.models.process import Process


@dataclass(frozen=True)
class Workload:
    """A validated, ordered collection of processes for a simulation."""

    processes: tuple[Process, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.processes, tuple):
            raise TypeError("processes must be tuple.")
        if not all(isinstance(process, Process) for process in self.processes):
            raise TypeError("processes must contain Process instances.")

        process_ids = [process.process_id for process in self.processes]
        if len(process_ids) != len(set(process_ids)):
            raise ValueError("process IDs must be unique.")

        known_ids = set(process_ids)
        for process in self.processes:
            for dependency in process.dependencies:
                if dependency not in known_ids:
                    raise ValueError(
                        f"process {process.process_id!r} depends on unknown process "
                        f"{dependency!r}."
                    )
                if dependency == process.process_id:
                    raise ValueError(
                        f"process {process.process_id!r} cannot depend on itself."
                    )

        self._validate_acyclic_dependencies()

    def _validate_acyclic_dependencies(self) -> None:
        dependencies = {
            process.process_id: process.dependencies for process in self.processes
        }
        complete: set[str] = set()
        active: set[str] = set()

        def visit(process_id: str) -> None:
            if process_id in complete:
                return
            if process_id in active:
                raise ValueError("process dependencies cannot contain a cycle.")
            active.add(process_id)
            for dependency in dependencies[process_id]:
                visit(dependency)
            active.remove(process_id)
            complete.add(process_id)

        for process_id in dependencies:
            visit(process_id)
