from patch_reviewer.cli import should_fail


def test_fail_policy():
    assert should_fail("critical", "high")
    assert should_fail("high", "high")
    assert not should_fail("medium", "high")
    assert should_fail("medium", "any")
    assert not should_fail("critical", "never")
