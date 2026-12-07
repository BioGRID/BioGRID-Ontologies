from tests.conftest import ROOT_TERM, VALID_BODY, ValidateText, messages

OBSOLETE_TERM = """
[Term]
id: TEST:0000003
name: Old child
is_obsolete: true
replaced_by: TEST:0000002
"""


def test_duplicate_id(validate_text: ValidateText) -> None:
    body = VALID_BODY + "\n[Term]\nid: TEST:0000002\nname: Twin\nis_a: TEST:0000001 ! Root\n"
    found = messages(validate_text(body))
    assert any(message.startswith("id TEST:0000002 is already used on line") for message in found)


def test_duplicate_active_name(validate_text: ValidateText) -> None:
    body = VALID_BODY + "\n[Term]\nid: TEST:0000003\nname: child\nis_a: TEST:0000001 ! Root\n"
    assert "name 'child' is already used by TEST:0000002" in messages(validate_text(body))


def test_obsolete_term_may_reuse_a_name(validate_text: ValidateText) -> None:
    body = VALID_BODY + OBSOLETE_TERM.replace("name: Old child", "name: Child")
    assert validate_text(body) == []


def test_is_a_to_unknown_term(validate_text: ValidateText) -> None:
    body = VALID_BODY.replace("is_a: TEST:0000001 ! Root", "is_a: TEST:0000099 ! Root")
    assert "is_a points at unknown term TEST:0000099" in messages(validate_text(body))


def test_is_a_comment_must_match_target_name(validate_text: ValidateText) -> None:
    body = VALID_BODY.replace("! Root", "! Rot")
    assert "comment '! Rot' does not match TEST:0000001's name 'Root'" in messages(
        validate_text(body)
    )


def test_is_a_without_comment_is_accepted(validate_text: ValidateText) -> None:
    assert validate_text(VALID_BODY.replace(" ! Root", "")) == []


def test_is_a_to_obsolete_term(validate_text: ValidateText) -> None:
    body = VALID_BODY + OBSOLETE_TERM
    body += "\n[Term]\nid: TEST:0000004\nname: Grandchild\nis_a: TEST:0000003 ! Old child\n"
    assert "is_a points at obsolete TEST:0000003" in messages(validate_text(body))


def test_replaced_by_must_exist(validate_text: ValidateText) -> None:
    body = VALID_BODY + OBSOLETE_TERM.replace("replaced_by: TEST:0000002", "replaced_by: TEST:9")
    assert "replaced_by points at unknown term TEST:9" in messages(validate_text(body))


def test_valid_obsolete_term(validate_text: ValidateText) -> None:
    assert validate_text(VALID_BODY + OBSOLETE_TERM) == []


def test_second_root(validate_text: ValidateText) -> None:
    body = VALID_BODY + "\n[Term]\nid: TEST:0000003\nname: Orphan\n"
    assert "has more than one root: TEST:0000001 and TEST:0000003 have no is_a" in messages(
        validate_text(body)
    )


def test_is_a_cycle(validate_text: ValidateText) -> None:
    body = (
        ROOT_TERM
        + "\n[Term]\nid: TEST:0000002\nname: A\nis_a: TEST:0000001 ! Root\nis_a: TEST:0000003 ! B\n"
        + "\n[Term]\nid: TEST:0000003\nname: B\nis_a: TEST:0000002 ! A\n"
    )
    found = messages(validate_text(body))
    assert any(message.startswith("is_a cycle:") for message in found), found
