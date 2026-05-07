"""Simple report model and artifact helpers."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from html import escape
from pathlib import Path


@dataclass(frozen=True)
class TestReportEntry:
    name: str
    status: str
    details: str = ""
    duration_seconds: float | None = None


@dataclass
class HtmlReport:
    """Small standalone HTML report writer."""

    title: str
    output_path: Path
    entries: list[TestReportEntry] = field(default_factory=list)

    def add_entry(
        self,
        name: str,
        status: str,
        *,
        details: str = "",
        duration_seconds: float | None = None,
    ) -> None:
        self.entries.append(
            TestReportEntry(
                name=name,
                status=status.upper(),
                details=details,
                duration_seconds=duration_seconds,
            )
        )

    def write(self) -> Path:
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self.output_path.write_text(self._render(), encoding="utf-8")
        return self.output_path

    def _render(self) -> str:
        generated_at = datetime.now(timezone.utc).isoformat()
        rows = "\n".join(self._render_row(entry) for entry in self.entries)
        return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{escape(self.title)}</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 2rem; color: #1f2937; }}
    table {{ border-collapse: collapse; width: 100%; }}
    th, td {{ border: 1px solid #d1d5db; padding: 0.6rem; text-align: left; }}
    th {{ background: #f3f4f6; }}
    .PASS {{ color: #047857; font-weight: 700; }}
    .FAIL {{ color: #b91c1c; font-weight: 700; }}
    .SKIP {{ color: #92400e; font-weight: 700; }}
  </style>
</head>
<body>
  <h1>{escape(self.title)}</h1>
  <p>Generated at {escape(generated_at)}</p>
  <table>
    <thead>
      <tr>
        <th>Test</th>
        <th>Status</th>
        <th>Duration</th>
        <th>Details</th>
      </tr>
    </thead>
    <tbody>
{rows}
    </tbody>
  </table>
</body>
</html>
"""

    @staticmethod
    def _render_row(entry: TestReportEntry) -> str:
        duration = "" if entry.duration_seconds is None else f"{entry.duration_seconds:.3f}s"
        return (
            "      <tr>"
            f"<td>{escape(entry.name)}</td>"
            f"<td class=\"{escape(entry.status)}\">{escape(entry.status)}</td>"
            f"<td>{escape(duration)}</td>"
            f"<td>{escape(entry.details)}</td>"
            "</tr>"
        )
