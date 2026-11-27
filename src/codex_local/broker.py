"""Capability broker: validates tool calls against granted capabilities."""
from pathlib import Path


class CapabilityError(Exception):
    pass


class Broker:
    def __init__(self, workspace, granted):
        self.root = Path(workspace).resolve()
        self.granted = set(granted)

    def _check(self, cap, rel):
        if cap not in self.granted:
            raise CapabilityError(f"capability not granted: {cap}")
        p = (self.root / rel).resolve()
        if self.root != p and self.root not in p.parents:
            raise CapabilityError("path escapes workspace")
        return p

    def read_file(self, rel):
        return self._check("read_file", rel).read_text()

    def write_file(self, rel, content):
        p = self._check("write_file", rel)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content)
