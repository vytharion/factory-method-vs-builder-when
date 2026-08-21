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


def _sample_sections() -> tuple[ReportSection, ...]:
    return (
        ReportSection(heading="Overview", body="Quarterly performance across all business units."),
        ReportSection(heading="Details", body="Revenue rose nine percent year over year."),
    )


def test_report_carries_required_metadata():
    report = Report(
        title="Q3 Financial Snapshot",
        sections=_sample_sections(),
        fmt=ReportFormat.PDF,
        author="analytics-team",
        generated_on=date(2026, 8, 21),
    )

    assert report.title == "Q3 Financial Snapshot"
    assert report.fmt is ReportFormat.PDF
    assert report.author == "analytics-team"
    assert report.orientation is PageOrientation.PORTRAIT
    assert report.page_size == "A4"


def test_report_word_count_sums_all_sections():
    report = Report(
        title="Weekly Ops",
        sections=_sample_sections(),
        fmt=ReportFormat.HTML,
        author="ops",
        generated_on=date(2026, 8, 21),
    )

    assert report.word_count() == 13


def test_report_has_section_lookup():
    report = Report(
        title="Weekly Ops",
        sections=_sample_sections(),
        fmt=ReportFormat.CSV,
        author="ops",
        generated_on=date(2026, 8, 21),
    )

    assert report.has_section("Overview") is True
    assert report.has_section("Missing") is False


def test_report_is_immutable():
    report = Report(
        title="Weekly Ops",
        sections=_sample_sections(),
        fmt=ReportFormat.HTML,
        author="ops",
        generated_on=date(2026, 8, 21),
    )

    with pytest.raises(Exception):
        report.title = "hacked"  # type: ignore[misc]


def test_optional_configuration_knobs_default_off():
    report = Report(
        title="Minimal",
        sections=_sample_sections(),
        fmt=ReportFormat.CSV,
        author="ops",
        generated_on=date(2026, 8, 21),
    )

    assert report.include_summary is False
    assert report.include_charts is False
    assert report.footer_text is None
    assert report.filters == ()
    assert report.delivery_channel is DeliveryChannel.LOCAL
    assert report.compression is CompressionType.NONE
    assert report.locale == "en-US"
    assert report.include_header is False
    assert report.header_text is None
