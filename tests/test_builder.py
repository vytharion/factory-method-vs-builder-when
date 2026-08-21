from datetime import date

from reports.builder import (
    ReportBuilder,
    financial_report,
    marketing_report,
    operations_report,
)
from reports.domain import (
    CompressionType,
    DeliveryChannel,
    PageOrientation,
    Report,
    ReportFormat,
    ReportSection,
)


GENERATED_ON = date(2026, 8, 21)


def test_minimal_builder_produces_a_report():
    report = (
        ReportBuilder()
        .titled("Ad Hoc")
        .authored_by("team-x")
        .as_pdf()
        .add_section("Overview", "Short body text.")
        .build(GENERATED_ON)
    )

    assert isinstance(report, Report)
    assert report.title == "Ad Hoc"
    assert report.author == "team-x"
    assert report.fmt is ReportFormat.PDF
    assert report.has_section("Overview")
    assert report.generated_on == GENERATED_ON


def test_every_setter_returns_the_same_builder_instance():
    builder = ReportBuilder()

    assert builder.titled("X") is builder
    assert builder.authored_by("y") is builder
    assert builder.as_csv() is builder
    assert builder.add_section("H", "b") is builder
    assert builder.in_landscape() is builder
    assert builder.deliver_by_email() is builder
    assert builder.gzipped() is builder
    assert builder.localized("vi-VN") is builder
    assert builder.with_header("hdr") is builder
    assert builder.with_footer("ftr") is builder
    assert builder.with_summary() is builder
    assert builder.with_charts() is builder
    assert builder.add_filter("region=eu") is builder


def test_builder_defaults_match_report_defaults():
    report = (
        ReportBuilder()
        .titled("Minimal")
        .authored_by("ops")
        .as_csv()
        .add_section("Overview", "body")
        .build(GENERATED_ON)
    )

    assert report.orientation is PageOrientation.PORTRAIT
    assert report.delivery_channel is DeliveryChannel.LOCAL
    assert report.compression is CompressionType.NONE
    assert report.locale == "en-US"
    assert report.include_header is False
    assert report.header_text is None
    assert report.footer_text is None
    assert report.include_summary is False
    assert report.include_charts is False
    assert report.filters == ()
    assert report.page_size == "A4"


def test_fluent_chain_covers_every_axis_in_a_single_expression():
    report = (
        ReportBuilder()
        .titled("Full Configuration Sweep")
        .authored_by("audit-team")
        .as_pdf()
        .add_section("Cover", "cover body text")
        .add_section("Body", "main body text", show_in_toc=False)
        .in_landscape()
        .with_page_size("A3")
        .deliver_by_email()
        .gzipped()
        .localized("vi-VN")
        .with_header("Header line")
        .with_footer("Footer line")
        .with_summary()
        .with_charts()
        .add_filter("region=apac")
        .add_filter("year=2026")
        .build(GENERATED_ON)
    )

    assert report.orientation is PageOrientation.LANDSCAPE
    assert report.page_size == "A3"
    assert report.delivery_channel is DeliveryChannel.EMAIL
    assert report.compression is CompressionType.GZIP
    assert report.locale == "vi-VN"
    assert report.include_header is True
    assert report.header_text == "Header line"
    assert report.footer_text == "Footer line"
    assert report.include_summary is True
    assert report.include_charts is True
    assert report.filters == ("region=apac", "year=2026")


def test_sections_preserve_insertion_order():
    report = (
        ReportBuilder()
        .titled("Ordered")
        .authored_by("me")
        .as_csv()
        .add_section("First", "one")
        .add_section("Second", "two")
        .add_section("Third", "three")
        .build(GENERATED_ON)
    )

    headings = [s.heading for s in report.sections]
    assert headings == ["First", "Second", "Third"]


def test_show_in_toc_is_threaded_through_add_section():
    report = (
        ReportBuilder()
        .titled("Toc")
        .authored_by("me")
        .as_pdf()
        .add_section("Visible", "body", show_in_toc=True)
        .add_section("Hidden", "body", show_in_toc=False)
        .build(GENERATED_ON)
    )

    assert report.sections[0].show_in_toc is True
    assert report.sections[1].show_in_toc is False


def test_generic_setters_accept_enum_values():
    report = (
        ReportBuilder()
        .titled("Enum-fed")
        .authored_by("ops")
        .with_format(ReportFormat.HTML)
        .add_section("S", "b")
        .deliver_via(DeliveryChannel.S3)
        .compressed_with(CompressionType.ZIP)
        .build(GENERATED_ON)
    )

    assert report.fmt is ReportFormat.HTML
    assert report.delivery_channel is DeliveryChannel.S3
    assert report.compression is CompressionType.ZIP


def test_add_sections_bulk_extends_existing_list():
    extra = (
        ReportSection(heading="Extra1", body="one"),
        ReportSection(heading="Extra2", body="two"),
    )
    report = (
        ReportBuilder()
        .titled("Bulk")
        .authored_by("me")
        .as_pdf()
        .add_section("Head", "start")
        .add_sections(extra)
        .build(GENERATED_ON)
    )

    headings = [s.heading for s in report.sections]
    assert headings == ["Head", "Extra1", "Extra2"]


def test_builder_can_be_reused_via_snapshot_semantics():
    """Calling build twice yields two independent frozen Reports."""
    builder = (
        ReportBuilder()
        .titled("Reused")
        .authored_by("me")
        .as_pdf()
        .add_section("Head", "body")
    )

    first = builder.build(GENERATED_ON)
    second = builder.deliver_by_email().build(GENERATED_ON)

    assert first.delivery_channel is DeliveryChannel.LOCAL
    assert second.delivery_channel is DeliveryChannel.EMAIL
    assert first is not second


def test_preset_financial_report_matches_factory_shape():
    report = financial_report().build(GENERATED_ON)

    assert report.title == "Financial Snapshot"
    assert report.author == "finance-team"
    assert report.fmt is ReportFormat.PDF
    assert report.has_section("Revenue")


def test_preset_operations_report_matches_factory_shape():
    report = operations_report().build(GENERATED_ON)

    assert report.title == "Weekly Operations"
    assert report.fmt is ReportFormat.CSV
    assert report.has_section("Throughput")


def test_preset_marketing_report_matches_factory_shape():
    report = marketing_report().build(GENERATED_ON)

    assert report.title == "Marketing Digest"
    assert report.fmt is ReportFormat.HTML
    assert report.orientation is PageOrientation.LANDSCAPE


def test_preset_composes_further_with_extra_fluent_calls():
    """The combinatorial ask from step 3 collapses to a single chain."""
    report = (
        financial_report()
        .deliver_by_email()
        .with_footer("Delivered by the finance mailer job.")
        .build(GENERATED_ON)
    )

    assert report.delivery_channel is DeliveryChannel.EMAIL
    assert report.footer_text == "Delivered by the finance mailer job."
    assert report.fmt is ReportFormat.PDF


def test_localized_marketing_variant_via_builder_chain():
    """No new subclass: locale + header land as chained setters."""
    report = (
        marketing_report()
        .deliver_by_email()
        .localized("vi-VN")
        .with_header("Marketing Weekly")
        .build(GENERATED_ON)
    )

    assert report.locale == "vi-VN"
    assert report.include_header is True
    assert report.header_text == "Marketing Weekly"
    assert report.delivery_channel is DeliveryChannel.EMAIL


def test_ftp_zip_operations_variant_via_builder_chain():
    report = (
        operations_report()
        .deliver_via_ftp()
        .zipped()
        .build(GENERATED_ON)
    )

    assert report.delivery_channel is DeliveryChannel.FTP
    assert report.compression is CompressionType.ZIP


def test_s3_gzip_financial_variant_via_builder_chain():
    report = (
        financial_report()
        .deliver_to_s3()
        .gzipped()
        .build(GENERATED_ON)
    )

    assert report.delivery_channel is DeliveryChannel.S3
    assert report.compression is CompressionType.GZIP


def test_result_is_still_the_immutable_report_dataclass():
    report = (
        ReportBuilder()
        .titled("Frozen")
        .authored_by("me")
        .as_pdf()
        .add_section("H", "b")
        .build(GENERATED_ON)
    )

    import pytest

    with pytest.raises(Exception):
        report.title = "hacked"  # type: ignore[misc]
