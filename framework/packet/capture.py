"""tcpdump capture orchestration."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import subprocess
from typing import Sequence


@dataclass
class TcpdumpCapture:
    """Manage a tcpdump process running inside a namespace."""

    namespace: str
    interface: str
    output_file: Path
    packet_filter: Sequence[str] = ()
    process: subprocess.Popen[str] | None = None

    def start(self) -> None:
        self.output_file.parent.mkdir(parents=True, exist_ok=True)
        command = [
            "ip",
            "netns",
            "exec",
            self.namespace,
            "tcpdump",
            "-i",
            self.interface,
            "-nn",
            "-vv",
            "-w",
            str(self.output_file),
            *self.packet_filter,
        ]
        self.process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

    def stop(self, *, timeout_seconds: int = 5) -> None:
        if self.process is None:
            return
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=timeout_seconds)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait(timeout=timeout_seconds)

    def read_text(self) -> str:
        """Return decoded tcpdump output from a pcap file."""

        if not self.output_file.exists():
            return ""
        result = subprocess.run(
            ["tcpdump", "-nn", "-vv", "-r", str(self.output_file)],
            capture_output=True,
            text=True,
            check=False,
        )
        return result.stdout + result.stderr
