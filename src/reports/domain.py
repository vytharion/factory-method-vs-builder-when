from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from typing import Optional


class ReportFormat(str, Enum):
    PDF = "pdf"
    CSV = "csv"
    HTML = "html"


class PageOrientation(str, Enum):
    PORTRAIT = "portrait"
    LANDSCAPE = "landscape"


@dataclass(frozen=True)
class ReportSection:
    heading: str
    body: str
    show_in_toc: bool = True


@dataclass(frozen=True)
class Report:
    title: str
    sections: tuple[ReportSection, ...]
    fmt: ReportFormat
    author: str
    generated_on: date
    orientation: PageOrientation = PageOrientation.PORTRAIT
    include_summary: bool = False
    include_charts: bool = False
    footer_text: Optional[str] = None
    filters: tuple[str, ...] = field(default_factory=tuple)
    page_size: str = "A4"

    def word_count(self) -> int:
        return sum(len(section.body.split()) for section in self.sections)

    def has_section(self, heading: str) -> bool:
        return any(section.heading == heading for section in self.sections)
