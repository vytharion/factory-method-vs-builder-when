from datetime import date

import pytest

from reports.domain import (
    CompressionType,
    DeliveryChannel,
    PageOrientation,
    Report,
    ReportFormat,
    ReportSection,
)
from reports.factory import (
    FinancialEmailPdfFactory,
    FinancialReportFactory,
    FinancialS3CompressedPdfFactory,
    MarketingEmailHtmlLocalizedFactory,
    MarketingReportFactory,
    OperationsFtpCsvFactory,
    OperationsReportFactory,
    ParametricReportFactory,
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


def test_default_delivery_channel_is_local():
    report = FinancialReportFactory().create_report(GENERATED_ON)

    assert report.delivery_channel is DeliveryChannel.LOCAL
    assert report.compression is CompressionType.NONE
    assert report.locale == "en-US"
    assert report.include_header is False
    assert report.header_text is None


def test_email_variant_overrides_delivery_and_footer():
    report = FinancialEmailPdfFactory().create_report(GENERATED_ON)

    assert report.delivery_channel is DeliveryChannel.EMAIL
    assert report.fmt is ReportFormat.PDF
    assert report.footer_text == "Delivered by the finance mailer job."


def test_s3_compressed_variant_sets_channel_and_compression():
    report = FinancialS3CompressedPdfFactory().create_report(GENERATED_ON)

    assert report.delivery_channel is DeliveryChannel.S3
    assert report.compression is CompressionType.GZIP
    assert report.fmt is ReportFormat.PDF


def test_ftp_zip_variant_sets_channel_and_compression():
    report = OperationsFtpCsvFactory().create_report(GENERATED_ON)

    assert report.delivery_channel is DeliveryChannel.FTP
    assert report.compression is CompressionType.ZIP
    assert report.fmt is ReportFormat.CSV


def test_localized_marketing_variant_sets_locale_and_header():
    report = MarketingEmailHtmlLocalizedFactory().create_report(GENERATED_ON)

    assert report.locale == "vi-VN"
    assert report.include_header is True
    assert report.header_text == "Marketing Weekly"
    assert report.delivery_channel is DeliveryChannel.EMAIL


def test_variant_count_grows_with_combinatorial_axes():
    """As axes multiply, so do the concrete subclasses — that is the pain."""
    variants: list[ReportFactory] = [
        FinancialReportFactory(),
        FinancialEmailPdfFactory(),
        FinancialS3CompressedPdfFactory(),
        OperationsReportFactory(),
        OperationsFtpCsvFactory(),
        MarketingReportFactory(),
        MarketingEmailHtmlLocalizedFactory(),
    ]

    reports = [f.create_report(GENERATED_ON) for f in variants]

    assert len(reports) == len(variants)
    channels = {r.delivery_channel for r in reports}
    assert DeliveryChannel.EMAIL in channels
    assert DeliveryChannel.S3 in channels
    assert DeliveryChannel.FTP in channels


def test_parametric_factory_accepts_every_axis_as_a_positional_argument():
    """The escape hatch: cram every axis into __init__.

    Notice how a caller must remember eleven positional arguments in
    the correct order. Add one more axis and every call site breaks.
    """
    factory = ParametricReportFactory(
        "Custom Report",
        (ReportSection(heading="Overview", body="short body text here."),),
        ReportFormat.PDF,
        "team-x",
        PageOrientation.LANDSCAPE,
        DeliveryChannel.EMAIL,
        CompressionType.GZIP,
        "vi-VN",
        True,
        "Custom Header",
        "Custom Footer",
    )

    report = factory.create_report(GENERATED_ON)

    assert report.title == "Custom Report"
    assert report.orientation is PageOrientation.LANDSCAPE
    assert report.delivery_channel is DeliveryChannel.EMAIL
    assert report.compression is CompressionType.GZIP
    assert report.locale == "vi-VN"
    assert report.include_header is True
    assert report.header_text == "Custom Header"
    assert report.footer_text == "Custom Footer"
