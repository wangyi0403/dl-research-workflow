"""Audit the bibliography actually referenced by a manuscript, without empty passes."""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
from pathlib import Path

from parsers import extract_latex_citation_keys


def read_sources(source: Path) -> tuple[dict[Path, str], list[dict]]:
    """Follow explicit local TeX includes; report unresolved inputs instead of guessing."""
    from tex_sources import TexSources
    tex = TexSources(source)
    docs = {p: re.sub(r"(?<!\\)((?:\\\\)*)%[^\n]*", r"\1", text) for p, text in tex.documents.items()}
    return docs, [{"severity": "error", "message": e} for e in dict.fromkeys(tex.errors)]


def bibliography_paths(documents: dict[Path, str]) -> list[Path]:
    found: list[Path] = []
    for source, content in documents.items():
        for command, value in re.findall(
            r"\\(bibliography|addbibresource)(?:\[[^\]]*\])?\s*\{([^}]+)\}", content
        ):
            for target in (value.split(",") if command == "bibliography" else [value]):
                path = source.parent / target.strip()
                if not path.suffix:
                    path = path.with_suffix(".bib")
                main_path = next(iter(documents)).parent / target.strip()
                if not main_path.suffix:
                    main_path = main_path.with_suffix(".bib")
                path = (main_path if main_path.is_file() else path).resolve()
                if path not in found:
                    found.append(path)
    return found


def load_verifier():
    skills_root = Path(__file__).resolve().parents[2]
    project_root = skills_root.parent.parent
    candidates = [
        project_root / ".agenthub/runtime/latex-paper-en/scripts/verify_bib.py",
        skills_root / "latex-paper-en/scripts/verify_bib.py",
    ]
    for path in candidates:
        if path.is_file():
            spec = importlib.util.spec_from_file_location("_audit_bib_verifier", path)
            if spec is not None and spec.loader is not None:
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                return module.BibTeXVerifier
    raise ImportError("The project-local latex-paper-en bibliography verifier is missing")


def check_online(entries: list[dict], email: str, issues: list[dict]) -> str:
    """Return the coverage gap, if any. Keep the existing missing-identifier scope."""
    if not entries:
        return "No BibTeX entries without DOI or URL were eligible for online lookup."
    try:
        from online_bib_verify import OnlineBibVerifier
    except ImportError:
        return "Optional online_bib_verify is unavailable. Verify metadata via an authorized source."
    client = OnlineBibVerifier(polite_email=email or None)
    unresolved = []
    for entry in entries:
        key = entry["key"]
        result = client.verify_entry({**entry["fields"], "key": key})
        if result.status == "mismatch":
            issues.append({"severity": "error", "key": key,
                           "message": f"{key}: online metadata mismatch: {', '.join(result.mismatches)}"})
        elif result.status != "verified":
            unresolved.append(key)
        elif result.suggested_doi:
            issues.append({"severity": "warning", "key": key,
                           "message": f"{key}: check suggested DOI {result.suggested_doi}"})
    return "Online lookup unresolved for: " + ", ".join(unresolved) if unresolved else ""


def check_bibliography(source: Path, *, online: bool = False, email: str = "") -> dict:
    source = source.resolve()
    if source.suffix.lower() not in {".tex", ".bib"}:
        return {"status": "SKIP", "issues": [], "detail": "Source-level bibliography check requires TeX or BibTeX"}
    if source.suffix.lower() == ".bib":
        documents, issues, paths = {}, [], [source]
    else:
        documents, issues = read_sources(source)
        paths = bibliography_paths(documents)
    content = "\n".join(documents.values())
    cited = set(extract_latex_citation_keys(content))
    inline_keys = set(re.findall(r"\\bibitem(?:\[[^\]]*\])?\s*\{([^}]+)\}", content))
    keys = set(inline_keys)
    count = len(inline_keys)
    candidates = []
    verifier_class = load_verifier() if paths else None
    for path in paths:
        if not path.is_file():
            issues.append({"severity": "error", "message": f"Bibliography file not found: {path}"})
            continue
        # The runtime verifier prints warnings to stdout if its optional online helper
        # is missing. Run its local checks independently to keep the JSON intact.
        verifier = verifier_class(str(path), online=False, style="default")
        result = verifier.verify()
        if online:
            lookup = {item["key"] for item in result["needs_online_check"]}
            candidates.extend(entry for entry in verifier.entries if entry["key"] in lookup)
        for issue in result["issues"]:
            issues.append({**issue, "message": f"{path.name}: {issue['message']}"})
        file_keys = {entry["key"] for entry in verifier.entries}
        duplicates = keys & file_keys
        if duplicates:
            issues.append({"severity": "error", "message": "Duplicate bibliography keys across sources: " + ", ".join(sorted(duplicates))})
        keys.update(file_keys)
        count += len(verifier.entries)
        if not verifier.entries:
            issues.append({"severity": "error", "message": f"Referenced bibliography has no entries: {path.name}"})
    missing = cited - keys
    if missing:
        issues.append({"severity": "error", "message": "Citations not found in bibliography: " + ", ".join(sorted(missing))})
    online_gap = check_online(candidates, email, issues) if online else ""
    if issues:
        status = "FAIL" if any(i["severity"] == "error" for i in issues) else "WARNING"
    else:
        status = "PASS" if paths or inline_keys else "NOT_APPLICABLE"
    report = {"status": status, "total_entries": count, "cited_keys": sorted(cited),
              "bibliographies": [str(p) for p in paths], "issues": issues,
              "detail": "Local identity/consistency check; scientific support still requires source verification"}
    if online_gap:
        report.update(online_status="UNAVAILABLE", message=online_gap)
        if status != "FAIL":
            report.update(status="UNAVAILABLE", local_status=status)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--online", action="store_true")
    parser.add_argument("--email", default="")
    args = parser.parse_args()
    result = check_bibliography(args.file, online=args.online, email=args.email)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    if result["status"] == "FAIL":
        return 1
    return 2 if args.online and result["status"] in {"UNAVAILABLE", "SKIP"} else 0


if __name__ == "__main__":
    raise SystemExit(main())
