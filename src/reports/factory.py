from __future__ import annotations

from abc import ABC, abstractmethod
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


class ReportFactory(ABC):
    """Factory Method base: fix the assembly, let subclasses vary the parts.

    Every axis a report can vary along becomes a hook method. The base
    class knows the assembly order; subclasses answer the small questions.
    """

    def create_report(self, generated_on: date) -> Report:
        return Report(
            title=self._title(),
            sections=self._sections(),
            fmt=self._format(),
            author=self._author(),
            generated_on=generated_on,
            orientation=self._orientation(),
            delivery_channel=self._delivery_channel(),
            compression=self._compression(),
            locale=self._locale(),
            include_header=self._include_header(),
            header_text=self._header_text(),
            footer_text=self._footer_text(),
        )

    @abstractmethod
    def _title(self) -> str:
        ...

    @abstractmethod
    def _sections(self) -> tuple[ReportSection, ...]:
        ...

    @abstractmethod
    def _format(self) -> ReportFormat:
        ...

    @abstractmethod
    def _author(self) -> str:
        ...

    def _orientation(self) -> PageOrientation:
        return PageOrientation.PORTRAIT

    def _delivery_channel(self) -> DeliveryChannel:
        return DeliveryChannel.LOCAL

    def _compression(self) -> CompressionType:
        return CompressionType.NONE

    def _locale(self) -> str:
        return "en-US"

    def _include_header(self) -> bool:
        return False

    def _header_text(self) -> Optional[str]:
        return None

    def _footer_text(self) -> Optional[str]:
        return None


class FinancialReportFactory(ReportFactory):
    def _title(self) -> str:
        return "Financial Snapshot"

    def _sections(self) -> tuple[ReportSection, ...]:
        return (
            ReportSection(
                heading="Overview",
                body="Quarterly performance across all business units held steady.",
            ),
            ReportSection(
                heading="Revenue",
                body="Revenue rose nine percent year over year in the reporting window.",
            ),
            ReportSection(
                heading="Expenses",
                body="Operating expenses tracked slightly below the approved plan.",
            ),
        )

    def _format(self) -> ReportFormat:
        return ReportFormat.PDF

    def _author(self) -> str:
        return "finance-team"


class OperationsReportFactory(ReportFactory):
    def _title(self) -> str:
        return "Weekly Operations"

    def _sections(self) -> tuple[ReportSection, ...]:
        return (
            ReportSection(
                heading="Incidents",
                body="Two minor incidents were resolved within the one hour target window.",
            ),
            ReportSection(
                heading="Throughput",
                body="Order pipeline processed roughly one hundred thousand records this week.",
            ),
        )

    def _format(self) -> ReportFormat:
        return ReportFormat.CSV

    def _author(self) -> str:
        return "ops-team"


class MarketingReportFactory(ReportFactory):
    def _title(self) -> str:
        return "Marketing Digest"

    def _sections(self) -> tuple[ReportSection, ...]:
        return (
            ReportSection(
                heading="Campaigns",
                body="Three campaigns launched this cycle across paid and organic channels.",
            ),
            ReportSection(
                heading="Attribution",
                body="Blended acquisition cost improved by twelve percent over the prior cycle.",
            ),
        )

    def _format(self) -> ReportFormat:
        return ReportFormat.HTML

    def _author(self) -> str:
        return "marketing-team"

    def _orientation(self) -> PageOrientation:
        return PageOrientation.LANDSCAPE


class FinancialEmailPdfFactory(FinancialReportFactory):
    def _delivery_channel(self) -> DeliveryChannel:
        return DeliveryChannel.EMAIL

    def _footer_text(self) -> Optional[str]:
        return "Delivered by the finance mailer job."


class FinancialS3CompressedPdfFactory(FinancialReportFactory):
    def _delivery_channel(self) -> DeliveryChannel:
        return DeliveryChannel.S3

    def _compression(self) -> CompressionType:
        return CompressionType.GZIP


class OperationsFtpCsvFactory(OperationsReportFactory):
    def _delivery_channel(self) -> DeliveryChannel:
        return DeliveryChannel.FTP

    def _compression(self) -> CompressionType:
        return CompressionType.ZIP


class MarketingEmailHtmlLocalizedFactory(MarketingReportFactory):
    def _delivery_channel(self) -> DeliveryChannel:
        return DeliveryChannel.EMAIL

    def _locale(self) -> str:
        return "vi-VN"

    def _include_header(self) -> bool:
        return True

    def _header_text(self) -> Optional[str]:
        return "Marketing Weekly"


class ParametricReportFactory(ReportFactory):
    """The escape hatch teams reach for when the subclass explosion hurts.

    Every axis is now a positional constructor argument, so a single
    class can serve many variants. But callers must remember the order,
    the signature is now brittle, and every new axis breaks every
    call site. This is the pressure Builder was designed to release.
    """

    def __init__(
        self,
        title: str,
        sections: tuple[ReportSection, ...],
        fmt: ReportFormat,
        author: str,
        orientation: PageOrientation = PageOrientation.PORTRAIT,
        delivery_channel: DeliveryChannel = DeliveryChannel.LOCAL,
        compression: CompressionType = CompressionType.NONE,
        locale: str = "en-US",
        include_header: bool = False,
        header_text: Optional[str] = None,
        footer_text: Optional[str] = None,
    ) -> None:
        self._title_value = title
        self._sections_value = sections
        self._fmt_value = fmt
        self._author_value = author
        self._orientation_value = orientation
        self._delivery_channel_value = delivery_channel
        self._compression_value = compression
        self._locale_value = locale
        self._include_header_value = include_header
        self._header_text_value = header_text
        self._footer_text_value = footer_text

    def _title(self) -> str:
        return self._title_value

    def _sections(self) -> tuple[ReportSection, ...]:
        return self._sections_value

    def _format(self) -> ReportFormat:
        return self._fmt_value

    def _author(self) -> str:
        return self._author_value

    def _orientation(self) -> PageOrientation:
        return self._orientation_value

    def _delivery_channel(self) -> DeliveryChannel:
        return self._delivery_channel_value

    def _compression(self) -> CompressionType:
        return self._compression_value

    def _locale(self) -> str:
        return self._locale_value

    def _include_header(self) -> bool:
        return self._include_header_value

    def _header_text(self) -> Optional[str]:
        return self._header_text_value

    def _footer_text(self) -> Optional[str]:
        return self._footer_text_value
