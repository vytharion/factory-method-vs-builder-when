from datetime import date

import pytest

from reports.domain import PageOrientation, Report, ReportFormat
from reports.factory import (
    FinancialReportFactory,
    MarketingReportFactory,
    OperationsReportFactory,
    ReportFactory,
)


GENERATED_ON = date(2026, 8, 21)


def test_financial_factory_produces_pdf_report():
    report = FinancialReportFactory().create_report(GENERATED_ON)

    assert isinstance(report, Report)
    assert report.title == "Financial Snapshot"
    assert report.fmt is ReportFormat.PDF
    assert report.author == "finance-team"
    assert report.has_section("Revenue")


def test_operations_factory_produces_csv_report():
    report = OperationsReportFactory().create_report(GENERATED_ON)

    assert report.title == "Weekly Operations"
    assert report.fmt is ReportFormat.CSV
    assert report.author == "ops-team"
    assert report.has_section("Throughput")


def test_marketing_factory_produces_landscape_html_report():
    report = MarketingReportFactory().create_report(GENERATED_ON)

    assert report.fmt is ReportFormat.HTML
    assert report.orientation is PageOrientation.LANDSCAPE
    assert report.author == "marketing-team"


def test_factory_method_is_polymorphic():
    factories: list[ReportFactory] = [
        FinancialReportFactory(),
        OperationsReportFactory(),
        MarketingReportFactory(),
    ]

    reports = [f.create_report(GENERATED_ON) for f in factories]

    assert len(reports) == 3
    assert all(isinstance(r, Report) for r in reports)
    formats = {r.fmt for r in reports}
    assert formats == {ReportFormat.PDF, ReportFormat.CSV, ReportFormat.HTML}


def test_generated_on_is_passed_through_by_client():
    a_date = date(2025, 1, 15)
    report = FinancialReportFactory().create_report(a_date)

    assert report.generated_on == a_date


def test_factory_base_class_cannot_be_instantiated():
    with pytest.raises(TypeError):
        ReportFactory()  # type: ignore[abstract]


def test_every_factory_returns_at_least_one_section():
    factories: list[ReportFactory] = [
        FinancialReportFactory(),
        OperationsReportFactory(),
        MarketingReportFactory(),
    ]

    for factory in factories:
        report = factory.create_report(GENERATED_ON)
        assert len(report.sections) >= 1


def test_default_orientation_is_portrait():
    report = FinancialReportFactory().create_report(GENERATED_ON)

    assert report.orientation is PageOrientation.PORTRAIT
