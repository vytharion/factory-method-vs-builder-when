from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date

from reports.domain import PageOrientation, Report, ReportFormat, ReportSection


class ReportFactory(ABC):
    """Factory Method base: fix the assembly, let subclasses vary the parts."""

    def create_report(self, generated_on: date) -> Report:
        return Report(
            title=self._title(),
            sections=self._sections(),
            fmt=self._format(),
            author=self._author(),
            generated_on=generated_on,
            orientation=self._orientation(),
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
