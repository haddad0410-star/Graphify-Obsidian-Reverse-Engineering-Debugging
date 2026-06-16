"""
test_fix.py — Verifies that the fix in fixed_repo resolves the mutable default argument bug.

This test MUST PASS after the fix is applied. The fix changes:
    def foo(bar=[]):       →  def foo(bar=None):
                                  if bar is None: bar = []

These are identical tests to test_reproduction.py but they point to fixed_repo.
"""

import sys
import os
import importlib

# Point to the FIXED repo
FIXED_REPO = os.path.join(os.path.dirname(__file__), "..", "fixed_repo")
sys.path.insert(0, os.path.abspath(FIXED_REPO))

# We need to avoid import caching from test_reproduction.py (different sys.path)
# Use importlib to load from the correct path explicitly
import importlib.util


def load_fixed_foo():
    """Load foo() from fixed_repo, bypassing any cached version."""
    spec = importlib.util.spec_from_file_location(
        "fixed_foobar",
        os.path.join(os.path.abspath(FIXED_REPO), "snippets", "foobar.py")
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.foo


class TestMutableDefaultArgFix:
    """Tests that verify the mutable default argument bug is fixed."""

    def test_foo_first_call_returns_single_baz(self):
        """First call to foo() should return ['baz']."""
        foo = load_fixed_foo()
        result = foo()
        assert result == ["baz"], f"Expected ['baz'] but got {result}"

    def test_foo_second_call_still_returns_single_baz(self):
        """
        Second call to foo() should return ['baz'].
        With the fix, each call gets a fresh list — no accumulation.
        """
        foo = load_fixed_foo()
        result1 = foo()
        result2 = foo()
        assert result1 == ["baz"], f"First call: expected ['baz'] but got {result1}"
        assert result2 == ["baz"], (
            f"Second call: expected ['baz'] but got {result2}. "
            "If this fails, the fix was not applied correctly."
        )

    def test_foo_called_multiple_times_always_returns_single_baz(self):
        """
        Three successive calls should each return ['baz'].
        Each call uses a fresh list because the fix uses None as sentinel.
        """
        foo = load_fixed_foo()
        for call_num in range(1, 4):
            result = foo()
            assert result == ["baz"], (
                f"Call #{call_num}: Expected ['baz'] but got {result}."
            )

    def test_foo_with_explicit_arg_still_works(self):
        """Passing an explicit argument should still work correctly after fix."""
        foo = load_fixed_foo()
        result = foo(bar=["existing"])
        assert result == ["existing", "baz"], f"Expected ['existing', 'baz'] but got {result}"

    def test_foo_calls_are_independent(self):
        """Each call without arguments must return a fresh independent list."""
        foo = load_fixed_foo()
        result1 = foo()
        result2 = foo()
        # They should be equal in value
        assert result1 == result2 == ["baz"]
        # But they should NOT be the same object (no shared state)
        assert result1 is not result2, (
            "The two calls returned the same list object, indicating shared mutable state."
        )
