from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Optional

from reports.domain import (
    CompressionType,
    DeliveryChannel,
    PageOrientation,
    Report,
    ReportFormat,
    ReportSection,
)


class ReportBuildError(ValueError):
    """Raised by ReportBuilder.build() when required fields are missing or inconsistent.

    Subclasses ValueError so callers that already trap the wide bucket keep
    working, but the specific type lets tests + upstream handlers pick out
    builder-shaped failures without matching on message text.
    """


@dataclass
class _BuilderState:
    title: Optional[str] = None
    author: Optional[str] = None
    fmt: Optional[ReportFormat] = None
    sections: list[ReportSection] = field(default_factory=list)
    orientation: PageOrientation = PageOrientation.PORTRAIT
    delivery_channel: DeliveryChannel = DeliveryChannel.LOCAL
    compression: CompressionType = CompressionType.NONE
    locale: str = "en-US"
    include_header: bool = False
    header_text: Optional[str] = None
    footer_text: Optional[str] = None
    page_size: str = "A4"
    include_summary: bool = False
    include_charts: bool = False
    filters: list[str] = field(default_factory=list)


class ReportBuilder:
    """Fluent Builder for `Report`.

    Every configuration axis is a small named method that returns self,
    so the call site reads like a sentence and only mentions the knobs
    it actually cares about. `build(generated_on)` freezes the accumulated
    state into an immutable Report.
    """

    def __init__(self) -> None:
        self._state = _BuilderState()

    def titled(self, title: str) -> "ReportBuilder":
        self._state.title = title
        return self

    def authored_by(self, author: str) -> "ReportBuilder":
        self._state.author = author
        return self

    def as_pdf(self) -> "ReportBuilder":
        self._state.fmt = ReportFormat.PDF
        return self

    def as_csv(self) -> "ReportBuilder":
        self._state.fmt = ReportFormat.CSV
        return self

    def as_html(self) -> "ReportBuilder":
        self._state.fmt = ReportFormat.HTML
        return self

    def with_format(self, fmt: ReportFormat) -> "ReportBuilder":
        self._state.fmt = fmt
        return self

    def add_section(
        self,
        heading: str,
        body: str,
        show_in_toc: bool = True,
    ) -> "ReportBuilder":
        self._state.sections.append(
            ReportSection(heading=heading, body=body, show_in_toc=show_in_toc)
        )
        return self

    def add_sections(self, sections: tuple[ReportSection, ...]) -> "ReportBuilder":
        self._state.sections.extend(sections)
        return self

    def in_landscape(self) -> "ReportBuilder":
        self._state.orientation = PageOrientation.LANDSCAPE
        return self

    def in_portrait(self) -> "ReportBuilder":
        self._state.orientation = PageOrientation.PORTRAIT
        return self

    def with_page_size(self, page_size: str) -> "ReportBuilder":
        self._state.page_size = page_size
        return self

    def deliver_locally(self) -> "ReportBuilder":
        self._state.delivery_channel = DeliveryChannel.LOCAL
        return self

    def deliver_by_email(self) -> "ReportBuilder":
        self._state.delivery_channel = DeliveryChannel.EMAIL
        return self

    def deliver_to_s3(self) -> "ReportBuilder":
        self._state.delivery_channel = DeliveryChannel.S3
        return self

    def deliver_via_ftp(self) -> "ReportBuilder":
        self._state.delivery_channel = DeliveryChannel.FTP
        return self

    def deliver_via(self, channel: DeliveryChannel) -> "ReportBuilder":
        self._state.delivery_channel = channel
        return self

    def compressed_with(self, compression: CompressionType) -> "ReportBuilder":
        self._state.compression = compression
        return self

    def gzipped(self) -> "ReportBuilder":
        self._state.compression = CompressionType.GZIP
        return self

    def zipped(self) -> "ReportBuilder":
        self._state.compression = CompressionType.ZIP
        return self

    def localized(self, locale: str) -> "ReportBuilder":
        self._state.locale = locale
        return self

    def with_header(self, text: str) -> "ReportBuilder":
        self._state.include_header = True
        self._state.header_text = text
        return self

    def with_footer(self, text: str) -> "ReportBuilder":
        self._state.footer_text = text
        return self

    def with_summary(self) -> "ReportBuilder":
        self._state.include_summary = True
        return self

    def with_charts(self) -> "ReportBuilder":
        self._state.include_charts = True
        return self

    def add_filter(self, filter_expression: str) -> "ReportBuilder":
        self._state.filters.append(filter_expression)
        return self

    def build(self, generated_on: date) -> Report:
        state = self._state
        self._validate(state)
        assert state.title is not None
        assert state.author is not None
        assert state.fmt is not None
        return Report(
            title=state.title,
            sections=tuple(state.sections),
            fmt=state.fmt,
            author=state.author,
            generated_on=generated_on,
            orientation=state.orientation,
            include_summary=state.include_summary,
            include_charts=state.include_charts,
            footer_text=state.footer_text,
            filters=tuple(state.filters),
            page_size=state.page_size,
            delivery_channel=state.delivery_channel,
            compression=state.compression,
            locale=state.locale,
            include_header=state.include_header,
            header_text=state.header_text,
        )

    @staticmethod
    def _validate(state: _BuilderState) -> None:
        _require_non_blank(state.title, "title")
        _require_non_blank(state.author, "author")
        _require_format(state.fmt)
        _require_sections(state.sections)
        _require_page_size(state.page_size)
        _require_locale(state.locale)
        _require_header_pairing(state.include_header, state.header_text)
        _require_no_blank_filters(state.filters)


def _require_non_blank(value: Optional[str], field_name: str) -> None:
    if value is None or not value.strip():
        raise ReportBuildError(
            f"{field_name} is required and must be non-empty before build()"
        )


def _require_format(fmt: Optional[ReportFormat]) -> None:
    if fmt is None:
        raise ReportBuildError(
            "format is required — call as_pdf() / as_csv() / as_html() / "
            "with_format(...) before build()"
        )


def _require_sections(sections: list[ReportSection]) -> None:
    if not sections:
        raise ReportBuildError(
            "at least one section is required — call add_section(...) before build()"
        )


def _require_page_size(page_size: str) -> None:
    if not page_size or not page_size.strip():
        raise ReportBuildError("page_size must be a non-empty string")


def _require_locale(locale: str) -> None:
    if not locale or not locale.strip():
        raise ReportBuildError("locale must be a non-empty string")


def _require_header_pairing(include_header: bool, header_text: Optional[str]) -> None:
    if not include_header:
        return
    if header_text is None or not header_text.strip():
        raise ReportBuildError(
            "header_text must be non-empty when include_header is enabled — "
            "call with_header(text) instead of setting the flag alone"
        )


def _require_no_blank_filters(filters: list[str]) -> None:
    for expression in filters:
        if not expression or not expression.strip():
            raise ReportBuildError("filter expressions must be non-empty strings")


def financial_report() -> ReportBuilder:
    return (
        ReportBuilder()
        .titled("Financial Snapshot")
        .authored_by("finance-team")
        .as_pdf()
        .add_section(
            "Overview",
            "Quarterly performance across all business units held steady.",
        )
        .add_section(
            "Revenue",
            "Revenue rose nine percent year over year in the reporting window.",
        )
        .add_section(
            "Expenses",
            "Operating expenses tracked slightly below the approved plan.",
        )
    )


def operations_report() -> ReportBuilder:
    return (
        ReportBuilder()
        .titled("Weekly Operations")
        .authored_by("ops-team")
        .as_csv()
        .add_section(
            "Incidents",
            "Two minor incidents were resolved within the one hour target window.",
        )
        .add_section(
            "Throughput",
            "Order pipeline processed roughly one hundred thousand records this week.",
        )
    )


def marketing_report() -> ReportBuilder:
    return (
        ReportBuilder()
        .titled("Marketing Digest")
        .authored_by("marketing-team")
        .as_html()
        .in_landscape()
        .add_section(
            "Campaigns",
            "Three campaigns launched this cycle across paid and organic channels.",
        )
        .add_section(
            "Attribution",
            "Blended acquisition cost improved by twelve percent over the prior cycle.",
        )
    )
