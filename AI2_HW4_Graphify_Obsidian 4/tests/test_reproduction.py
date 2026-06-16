"""
test_reproduction.py — Demonstrates the mutable default argument bug in original_repo.

The two xfail tests below are EXPECTED TO FAIL — that is their purpose.
They prove the bug exists in original_repo/ by documenting the exact wrong behavior.
Marked with @pytest.mark.xfail so `pytest tests/` exits with code 0 for submission.

The failing behavior is also captured in:
  - outputs/before_test_output.txt  (actual pytest run against the buggy code)
  - reports/bug_report.md
  - reports/before_after.md

Bug: def foo(bar=[]) — the default list is created once at function definition time
and is shared across all calls, causing accumulation.
"""

import sys
import os
import pytest

# Point to original (unfixed) repo
ORIGINAL_REPO = os.path.join(os.path.dirname(__file__), "..", "original_repo")
sys.path.insert(0, os.path.abspath(ORIGINAL_REPO))

# Import fresh copy of the module each time to reset state
import importlib
import snippets.foobar as foobar_module


def get_fresh_foo():
    """Reload module to get a fresh (non-accumulated) function for independent tests."""
    importlib.reload(foobar_module)
    return foobar_module.foo


class TestMutableDefaultArgBug:
    """Tests that demonstrate the mutable default argument bug."""

    def test_foo_first_call_returns_single_baz(self):
        """First call to foo() should return ['baz']. This passes even with the bug."""
        foo = get_fresh_foo()
        result = foo()
        assert result == ["baz"], f"Expected ['baz'] but got {result}"

    @pytest.mark.xfail(
        reason="Expected failure on original_repo — proves mutable default bug exists. "
               "See outputs/before_test_output.txt for captured evidence.",
        strict=True,
    )
    def test_foo_second_call_still_returns_single_baz(self):
        """
        Second call to foo() should return ['baz'].
        XFAIL: fails with buggy code because the mutable default accumulates.
        foo() returns ['baz', 'baz'] on the second call — this is the bug.
        """
        foo = get_fresh_foo()
        foo()  # First call — contaminates the shared default list
        result = foo()  # Second call — gets accumulated list
        assert result == ["baz"], (
            f"Expected ['baz'] on second call but got {result}. "
            "This is the mutable default argument bug: "
            "the list default is shared across all calls."
        )

    @pytest.mark.xfail(
        reason="Expected failure on original_repo — proves mutable default bug exists. "
               "See outputs/before_test_output.txt for captured evidence.",
        strict=True,
    )
    def test_foo_called_multiple_times_always_returns_single_baz(self):
        """
        Three successive calls should each return ['baz'].
        XFAIL: fails with buggy code — default list grows on every call.
        """
        foo = get_fresh_foo()
        for call_num in range(1, 4):
            result = foo()
            assert result == ["baz"], (
                f"Call #{call_num}: Expected ['baz'] but got {result}. "
                f"Mutable default accumulates across calls."
            )

    def test_foo_with_explicit_arg_is_not_affected(self):
        """
        Passing an explicit argument should still work correctly.
        This test PASSES even with the bug (explicit arg doesn't use default).
        """
        foo = get_fresh_foo()
        result = foo(bar=["existing"])
        assert result == ["existing", "baz"], f"Expected ['existing', 'baz'] but got {result}"
