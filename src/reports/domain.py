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


class DeliveryChannel(str, Enum):
    LOCAL = "local"
    EMAIL = "email"
    S3 = "s3"
    FTP = "ftp"


class CompressionType(str, Enum):
    NONE = "none"
    GZIP = "gzip"
    ZIP = "zip"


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
    delivery_channel: DeliveryChannel = DeliveryChannel.LOCAL
    compression: CompressionType = CompressionType.NONE
    locale: str = "en-US"
    include_header: bool = False
    header_text: Optional[str] = None

    def word_count(self) -> int:
        return sum(len(section.body.split()) for section in self.sections)

    def has_section(self, heading: str) -> bool:
        return any(section.heading == heading for section in self.sections)
