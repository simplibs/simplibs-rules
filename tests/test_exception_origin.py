from simplibs.exception.testing import assert_exception_origin


def test_every_card_names_the_library_as_its_origin() -> None:
    # This library also requires its own prefix in every `error_name`
    assert_exception_origin("simplibs.rules", prefix="RULES_")
