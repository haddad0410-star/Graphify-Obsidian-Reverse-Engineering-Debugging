"""
Patcher — applies and verifies the mutable default argument fix.
Reads original_repo/snippets/foobar.py and writes fixed_repo/snippets/foobar.py.
"""
import os
import sys
import shutil

BUGGY_SIGNATURE = "def foo(bar=[]):"
FIXED_LINES = [
    "def foo(bar=None):\n",
    "    if bar is None:\n",
    "        bar = []\n",
]


def apply_fix(original_path: str, fixed_path: str) -> dict:
    with open(original_path, "r") as f:
        original_lines = f.readlines()

    patched_lines = []
    bug_found = False
    for line in original_lines:
        if BUGGY_SIGNATURE in line:
            bug_found = True
            indent = line[: len(line) - len(line.lstrip())]
            for fl in FIXED_LINES:
                patched_lines.append(indent + fl.lstrip())
        else:
            patched_lines.append(line)

    os.makedirs(os.path.dirname(fixed_path), exist_ok=True)
    with open(fixed_path, "w") as f:
        f.writelines(patched_lines)

    return {
        "original": original_path,
        "fixed": fixed_path,
        "bug_found": bug_found,
        "lines_before": len(original_lines),
        "lines_after": len(patched_lines),
    }


def verify_fix(fixed_path: str) -> dict:
    with open(fixed_path, "r") as f:
        content = f.read()
    has_none_default = "def foo(bar=None):" in content
    has_none_guard = "if bar is None:" in content
    no_mutable_default = "def foo(bar=[]):" not in content
    return {
        "fixed_path": fixed_path,
        "has_none_default": has_none_default,
        "has_none_guard": has_none_guard,
        "no_mutable_default": no_mutable_default,
        "fix_valid": has_none_default and has_none_guard and no_mutable_default,
    }


if __name__ == "__main__":
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    original = os.path.join(base, "original_repo", "snippets", "foobar.py")
    fixed = os.path.join(base, "fixed_repo", "snippets", "foobar.py")

    result = apply_fix(original, fixed)
    verification = verify_fix(fixed)
    print(f"Patch applied: bug_found={result['bug_found']}")
    print(f"Verification:  fix_valid={verification['fix_valid']}")
    if not verification["fix_valid"]:
        print("ERROR: Fix verification failed!", file=sys.stderr)
        sys.exit(1)
    else:
        print("SUCCESS: Fix verified.")
