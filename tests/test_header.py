import pytest

from tests.conftest import HEADER, VALID_BODY, ValidateText, messages


def test_valid_file_has_no_issues(validate_text: ValidateText) -> None:
    assert validate_text(VALID_BODY) == []


@pytest.mark.parametrize("tag", ["format-version", "data-version", "date", "default-namespace"])
def test_missing_required_header_tag(validate_text: ValidateText, tag: str) -> None:
    header = "".join(line + "\n" for line in HEADER.splitlines() if not line.startswith(tag))
    assert f"header has no {tag!r}" in messages(validate_text(VALID_BODY, header=header))


def test_wrong_format_version(validate_text: ValidateText) -> None:
    header = HEADER.replace("format-version: 1.2", "format-version: 1.4")
    assert "format-version is '1.4', expected '1.2'" in messages(
        validate_text(VALID_BODY, header=header)
    )


@pytest.mark.parametrize(
    ("date", "expected"),
    [
        ("28:6:2020 08:55", "is not dd:MM:yyyy HH:mm, zero-padded"),
        ("2020-06-28 08:55", "is not dd:MM:yyyy HH:mm, zero-padded"),
        ("31:02:2020 08:55", "is not a real date and time"),
    ],
)
def test_bad_date(validate_text: ValidateText, date: str, expected: str) -> None:
    header = HEADER.replace("date: 07:12:2026 12:00", f"date: {date}")
    found = messages(validate_text(VALID_BODY, header=header))
    assert any(expected in message for message in found), found


def test_unknown_header_tag(validate_text: ValidateText) -> None:
    header = HEADER + "data_version: 2\n"
    assert "unknown header tag 'data_version'" in messages(validate_text(VALID_BODY, header=header))


def test_repeated_header_tag(validate_text: ValidateText) -> None:
    header = HEADER + "data-version: 2.0\n"
    assert "header repeats 'data-version'" in messages(validate_text(VALID_BODY, header=header))
