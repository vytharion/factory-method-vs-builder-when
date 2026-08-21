from datetime import date

import pytest

from reports.builder import (
    ReportBuildError,
    ReportBuilder,
    financial_report,
)


GENERATED_ON = date(2026, 8, 21)


def _minimally_valid_builder() -> ReportBuilder:
    return (
        ReportBuilder()
        .titled("Valid Title")
        .authored_by("valid-author")
        .as_pdf()
        .add_section("Overview", "body")
    )


def test_build_error_is_a_value_error_subclass():
    assert issubclass(ReportBuildError, ValueError)


def test_missing_title_raises_report_build_error():
    builder = (
        ReportBuilder()
        .authored_by("me")
        .as_pdf()
        .add_section("Head", "body")
    )
    with pytest.raises(ReportBuildError, match="title is required"):
        builder.build(GENERATED_ON)


def test_empty_title_raises_report_build_error():
    builder = _minimally_valid_builder().titled("")
    with pytest.raises(ReportBuildError, match="title is required"):
        builder.build(GENERATED_ON)


def test_whitespace_only_title_raises_report_build_error():
    builder = _minimally_valid_builder().titled("   ")
    with pytest.raises(ReportBuildError, match="title is required"):
        builder.build(GENERATED_ON)


def test_missing_author_raises_report_build_error():
    builder = (
        ReportBuilder()
        .titled("Only Title")
        .as_pdf()
        .add_section("Head", "body")
    )
    with pytest.raises(ReportBuildError, match="author is required"):
        builder.build(GENERATED_ON)


def test_empty_author_raises_report_build_error():
    builder = _minimally_valid_builder().authored_by("")
    with pytest.raises(ReportBuildError, match="author is required"):
        builder.build(GENERATED_ON)


def test_missing_format_raises_report_build_error():
    builder = (
        ReportBuilder()
        .titled("Formatless")
        .authored_by("me")
        .add_section("Head", "body")
    )
    with pytest.raises(ReportBuildError, match="format is required"):
        builder.build(GENERATED_ON)


def test_missing_sections_raises_report_build_error():
    builder = (
        ReportBuilder()
        .titled("Sectionless")
        .authored_by("me")
        .as_pdf()
    )
    with pytest.raises(ReportBuildError, match="at least one section is required"):
        builder.build(GENERATED_ON)


def test_include_header_without_text_raises_report_build_error():
    """Setting include_header=True with no header_text is a half-built state.

    The convenience method with_header(text) sets both slots atomically, but
    a caller could mutate the flag through a future setter or a subclass and
    slip past the pairing. Validation catches that at build time.
    """
    builder = _minimally_valid_builder()
    builder._state.include_header = True
    builder._state.header_text = None
    with pytest.raises(ReportBuildError, match="header_text must be non-empty"):
        builder.build(GENERATED_ON)


def test_include_header_with_blank_text_raises_report_build_error():
    builder = _minimally_valid_builder()
    builder._state.include_header = True
    builder._state.header_text = "   "
    with pytest.raises(ReportBuildError, match="header_text must be non-empty"):
        builder.build(GENERATED_ON)


def test_with_header_convenience_method_stays_valid():
    """The public with_header(text) API sets both slots so validation passes."""
    report = _minimally_valid_builder().with_header("Header line").build(GENERATED_ON)
    assert report.include_header is True
    assert report.header_text == "Header line"


def test_blank_filter_expression_raises_report_build_error():
    builder = _minimally_valid_builder().add_filter("region=eu").add_filter("")
    with pytest.raises(ReportBuildError, match="filter expressions must be non-empty"):
        builder.build(GENERATED_ON)


def test_whitespace_only_filter_expression_raises_report_build_error():
    builder = _minimally_valid_builder().add_filter("   ")
    with pytest.raises(ReportBuildError, match="filter expressions must be non-empty"):
        builder.build(GENERATED_ON)


def test_blank_page_size_raises_report_build_error():
    builder = _minimally_valid_builder().with_page_size("")
    with pytest.raises(ReportBuildError, match="page_size must be a non-empty string"):
        builder.build(GENERATED_ON)


def test_blank_locale_raises_report_build_error():
    builder = _minimally_valid_builder().localized("")
    with pytest.raises(ReportBuildError, match="locale must be a non-empty string"):
        builder.build(GENERATED_ON)


def test_validation_fires_before_frozen_report_construction():
    """The Builder's own validation must reject bad state, not fall through to Report.

    If validation were removed, a title="" would still make it into the frozen
    dataclass. Asserting the error type here pins that the Builder — not the
    dataclass — is the layer catching the missing field.
    """
    builder = (
        ReportBuilder()
        .authored_by("me")
        .as_pdf()
        .add_section("Head", "body")
    )
    with pytest.raises(ReportBuildError):
        builder.build(GENERATED_ON)


def test_error_message_names_the_missing_field():
    """Error messages must name which field is wrong, not just 'invalid state'."""
    builder = (
        ReportBuilder()
        .titled("T")
        .as_pdf()
        .add_section("H", "b")
    )
    with pytest.raises(ReportBuildError) as excinfo:
        builder.build(GENERATED_ON)
    assert "author" in str(excinfo.value)


def test_all_presets_still_build_without_extra_configuration():
    """The three step-2 presets remain valid on their own after validation lands."""
    report = financial_report().build(GENERATED_ON)
    assert report.title == "Financial Snapshot"


def test_fluent_reuse_after_a_failed_build_still_works():
    """A rejected build() must not corrupt the staging state — the caller
    can add the missing piece and try again against the same builder."""
    builder = (
        ReportBuilder()
        .titled("Retryable")
        .as_pdf()
        .add_section("Head", "body")
    )
    with pytest.raises(ReportBuildError):
        builder.build(GENERATED_ON)

    report = builder.authored_by("late-author").build(GENERATED_ON)
    assert report.author == "late-author"
    assert report.title == "Retryable"
