"""Jinja2 configuration rendering helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Any


class ConfigRenderer:
    """Render network device configuration from Jinja2 templates."""

    def __init__(self, template_dir: Path | str) -> None:
        try:
            from jinja2 import Environment, FileSystemLoader, StrictUndefined
        except ImportError as exc:
            raise RuntimeError(
                "Jinja2 is required for config rendering. "
                "Install dependencies with: pip install -r requirements.txt"
            ) from exc

        self.template_dir = Path(template_dir)
        self.environment = Environment(
            loader=FileSystemLoader(self.template_dir),
            autoescape=False,
            trim_blocks=True,
            lstrip_blocks=True,
            undefined=StrictUndefined,
        )

    def render(self, template_name: str, **context: Any) -> str:
        template = self.environment.get_template(template_name)
        rendered = template.render(**context)
        return rendered.rstrip() + "\n"
