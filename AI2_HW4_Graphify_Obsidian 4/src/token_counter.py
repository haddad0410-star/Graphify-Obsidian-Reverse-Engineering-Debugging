"""
Token counter utility — estimates token usage for files and directories.
Uses chars÷4 approximation (standard for GPT/Claude tokenizers).
"""
import os


def count_chars(text: str) -> int:
    return len(text)


def estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def count_file(file_path: str) -> dict:
    try:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
        chars = count_chars(text)
        return {"file": file_path, "chars": chars, "tokens": estimate_tokens(text), "error": None}
    except Exception as e:
        return {"file": file_path, "chars": 0, "tokens": 0, "error": str(e)}


def count_directory(dir_path: str, extensions=None) -> list:
    results = []
    for root, _dirs, files in os.walk(dir_path):
        for fname in sorted(files):
            if extensions is None or any(fname.endswith(ext) for ext in extensions):
                full_path = os.path.join(root, fname)
                results.append(count_file(full_path))
    return results


def summarize(counts: list) -> dict:
    total_chars = sum(c["chars"] for c in counts)
    total_tokens = sum(c["tokens"] for c in counts)
    return {
        "files": len(counts),
        "total_chars": total_chars,
        "total_tokens": total_tokens,
        "breakdown": counts,
    }


if __name__ == "__main__":
    import sys
    import json

    target = sys.argv[1] if len(sys.argv) > 1 else "."
    ext_filter = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    counts = count_directory(target, ext_filter)
    print(json.dumps(summarize(counts), indent=2))
