import pytest

from tests.conftest import REGISTRY, ROOT_TERM, VALID_BODY, ValidateText, messages


def test_id_with_wrong_prefix(validate_text: ValidateText) -> None:
    body = VALID_BODY.replace("id: TEST:0000002", "id: OTHER:0000002")
    assert "id 'OTHER:0000002' is not TEST:<7 digits>" in messages(validate_text(body))


def test_id_with_wrong_digit_count(validate_text: ValidateText) -> None:
    body = VALID_BODY.replace("id: TEST:0000002", "id: TEST:000002")
    assert "id 'TEST:000002' is not TEST:<7 digits>" in messages(validate_text(body))


def test_registry_can_set_digit_count(validate_text: ValidateText) -> None:
    body = VALID_BODY.replace("TEST:0000001", "TEST:000001").replace("TEST:0000002", "TEST:000002")
    assert validate_text(body, registry=REGISTRY + "id_digits = 6\n") == []


@pytest.mark.parametrize("tag", ["id", "name"])
def test_term_missing_id_or_name(validate_text: ValidateText, tag: str) -> None:
    body = ROOT_TERM + "\n[Term]\n" + ("name: Child\n" if tag == "id" else "id: TEST:0000002\n")
    assert f"term has no {tag!r}" in messages(validate_text(body))


def test_repeated_single_value_tag(validate_text: ValidateText) -> None:
    body = VALID_BODY + "name: Child again\n"
    assert "term repeats 'name'" in messages(validate_text(body))


def test_unknown_term_tag(validate_text: ValidateText) -> None:
    body = VALID_BODY + "parent: TEST:0000001\n"
    assert "unknown term tag 'parent'" in messages(validate_text(body))


def test_unknown_stanza(validate_text: ValidateText) -> None:
    body = VALID_BODY + "\n[Termm]\nid: TEST:0000003\nname: Typo\n"
    assert "unknown stanza [Termm]" in messages(validate_text(body))


def test_malformed_def(validate_text: ValidateText) -> None:
    body = VALID_BODY + 'def: "No source list"\n'
    assert 'def is not "text" [xrefs]' in messages(validate_text(body))


def test_malformed_synonym(validate_text: ValidateText) -> None:
    body = VALID_BODY + 'synonym: "CH" abbreviation []\n'
    assert 'synonym is not "text" SCOPE [TYPE] [xrefs]' in messages(validate_text(body))


def test_undeclared_synonym_type(validate_text: ValidateText) -> None:
    body = VALID_BODY + 'synonym: "CH" EXACT acronym []\n'
    assert "synonym type 'acronym' has no synonymtypedef in the header" in messages(
        validate_text(body)
    )


def test_declared_synonym_type_is_accepted(validate_text: ValidateText) -> None:
    assert validate_text(VALID_BODY + 'synonym: "CH" EXACT abbreviation []\n') == []


def test_is_obsolete_must_be_boolean(validate_text: ValidateText) -> None:
    body = VALID_BODY + "is_obsolete: yes\n"
    assert "is_obsolete must be 'true' or 'false'" in messages(validate_text(body))


def test_obsolete_term_cannot_have_is_a(validate_text: ValidateText) -> None:
    body = VALID_BODY + "is_obsolete: true\n"
    assert "an obsolete term cannot have is_a" in messages(validate_text(body))


def test_replaced_by_only_on_obsolete_terms(validate_text: ValidateText) -> None:
    body = VALID_BODY + "replaced_by: TEST:0000001\n"
    assert "replaced_by is only for obsolete terms" in messages(validate_text(body))
