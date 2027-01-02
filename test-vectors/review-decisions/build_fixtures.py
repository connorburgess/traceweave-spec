#!/usr/bin/env python3
"""Rebuild the proposed review-decision vectors. Deterministic, offline.

Everything is synthetic. The signing key and the nonce come from fixed public labels: test only.
Each expected result is written by hand below; the checker must reach it on its own.

Usage: python3 -I build_fixtures.py [--check]
"""

from __future__ import annotations

import base64
import copy
import hashlib
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("check_review_decisions", HERE / "check_review_decisions.py")
D = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(D)
REG = D.REG

FIXTURE_NOTE = "TEST ONLY. Synthetic files and a public test key. Matches are written by hand; no comparison was run."
NOTICE = D.SCHEMAS[0]["properties"]["notice"]["const"]
NOW = "2027-01-02T12:00:00Z"
DROP = object()

# ---------------------------------------------------------------- synthetic files

PAD = """package strutil

// PadLeft fills text on the left until it is width runes wide.
func PadLeft(text string, width int, fill rune) string {
\tmissing := width - len([]rune(text))
\tif missing <= 0 {
\t\treturn text
\t}
\treturn strings.Repeat(string(fill), missing) + text
}
"""
SPAN = [4, 10]
PAD_REF = PAD.replace("missing", "short")  # the reference names one variable differently
CLAMP = """def clamp(value, low, high):
    if low > high:
        raise ValueError("low is above high")
    return max(low, min(value, high))
"""
CLAMP_SPAN = [1, 4]
FILES = {
    "pad.go": PAD,
    "pad-reference.go": PAD_REF,
    "pad-edited-above.go": PAD.replace("package strutil\n", 'package strutil\n\nimport "strings"\n'),
    "pad-line-changed.go": PAD.replace("missing <= 0", "missing < 1"),
    "pad-comment-added.go": PAD.replace("\t\treturn text\n", "\t\treturn text // already wide enough\n"),
    "pad-reindented.go": PAD.replace("\t", "    "),
    "pad-renamed.go": PAD.replace("missing", "gap"),
    "pad-crlf.go": PAD.replace("\n", "\r\n"),
    "pad-twice.go": PAD + "\n" + "\n".join(PAD.split("\n")[3:]),
    "pad-reference-changed.go": PAD_REF.replace("short <= 0", "short < 1"),
    "pad-reference-reindented.go": PAD_REF.replace("\t", "  "),
    "clamp.py": CLAMP,
    "clamp-reference.py": CLAMP.replace("value", "number"),
}


def lines_sha(name, span):
    return D.sha(D.matched_lines(FILES[name].encode(), span))


# ---------------------------------------------------------------- entries and lists

def entry(decision, path="vendor/strutil/pad.go", file="pad.go", reference="pad-reference.go", lines=SPAN, **extra):
    return {"project": {"path": path, "lines": lines, "linesSha256": lines_sha(file, lines)},
            "reference": {"linesSha256": lines_sha(reference, lines)},
            "decision": decision, "decidedBy": "reviewer-a", "decidedAt": "2026-12-01T09:00:00Z"} | extra


def listing(*entries):
    return {"decisionsVersion": "traceweave-review-decisions-draft-1", "notice": NOTICE, "decisions": list(entries)}


VENDORED = entry({"kind": "vendored-dependency", "package": {"name": "example.org/strutil", "version": "1.4.0"}})
OWN = entry({"kind": "own-origin", "repositoryCommit": "1" * 40})
REASON = "Argument order and early return follow the usual padding idiom; compared with the team on 1 December."
REVIEWED = entry({"kind": "reviewed", "reason": REASON}, expiresAt="2027-06-01T00:00:00Z")
CLAMP_OWN = entry({"kind": "own-origin"}, "src/clamp.py", "clamp.py", "clamp-reference.py", CLAMP_SPAN)
EXAMPLE = listing(
    VENDORED,
    entry({"kind": "own-origin", "repositoryCommit": "1" * 40}, "src/clamp.py", "clamp.py", "clamp-reference.py", CLAMP_SPAN),
    REVIEWED | {"project": REVIEWED["project"] | {"path": "src/text/pad.go"}})


def changed(value, path, new):
    """A copy with one member replaced, added or (DROP) removed. A path part that is a number indexes a list."""
    value = copy.deepcopy(value)
    *parents, last = [int(p) if p.isdigit() else p for p in path.split(".")]
    target = value
    for p in parents:
        target = target[p]
    if new is DROP:
        del target[last]
    else:
        target[last] = new
    return value


# ---------------------------------------------------------------- matches and cases

def place(path="vendor/strutil/pad.go", file="pad.go", reference="pad-reference.go", lines=SPAN, reference_lines=None,
          reference_path="lib/pad.go"):
    return {"path": path, "lines": lines, "file": file, "referencePath": reference_path,
            "referenceLines": reference_lines or lines, "referenceFile": reference}


PAD_PLACE = place()
CLAMP_PLACE = place("src/clamp.py", "clamp.py", "clamp-reference.py", CLAMP_SPAN, reference_path="lib/clamp.py")
GROUPS = {name: [] for name in D.GROUPS}


def case(group, name, description, value, states=(), places=(PAD_PLACE,), covers=None, *, checked=None, incomplete=0,
         as_of=NOW, used="used", signature="not-supplied", change=None, **inputs):
    """covers maps a match's position to the decision that keeps it quiet."""
    covers = covers or {}
    expected_places = [{"path": p["path"], "lines": p["lines"]} | (
        {"state": "quiet", "decision": covers[i]} if i in covers else {"state": "open"}) for i, p in enumerate(places)]
    opened = len(places) - len(covers)
    expected = {"list": used, "signature": signature, "decisions": list(states), "places": expected_places,
                "matches": {"total": len(places), "open": opened, "quiet": len(covers)}, "incomplete": incomplete}
    if change is not None:
        expected["listChange"] = {"added": change[0], "removed": change[1]}
    expected["reviewSuggested"] = opened > 0 or incomplete > 0 or used.startswith("refused")
    given = {"listText": value} if isinstance(value, str) else {"list": value}
    GROUPS[group].append({"id": name, "description": description, **given, "asOf": as_of,
                          "filesChecked": checked or sorted({p["path"] for p in places}), "places": list(places),
                          "incomplete": incomplete, **inputs, "expected": expected})


# ---------------------------------------------------------------- the signature: an ordinary registration of the list file

SEED = hashlib.sha256(b"traceweave review decisions fixture reviewer test key; public; never use").digest()
PUBLIC = REG.ed25519_public(SEED)
NONCE = hashlib.sha256(b"traceweave review decisions fixture nonce; public; never use").hexdigest()


def signed(value, name=D.SUBJECT_NAME, break_signature=False):
    data = D.dump(value)
    statement = {
        "_type": REG.STATEMENT_TYPE, "subject": [{"name": name, "digest": {"sha256": D.sha(data)}}],
        "predicateType": REG.PREDICATE_TYPE,
        "predicate": {
            "registrationVersion": REG.REGISTRATION_VERSION, "contentKind": "review-decisions", "nonce": NONCE,
            "possession": [{"subjectIndex": 0, "scheme": REG.POSSESSION_SCHEME, "sha256": REG.possession_digest(NONCE, data)}],
            "implementation": {"name": "build_fixtures.py", "version": "draft-1", "commit": "0" * 40},
            "specCommit": "0" * 40, "claims": {"createdAt": "2026-12-01T09:05:00Z"}}}
    payload = REG.jcs(statement)
    signature = bytearray(REG.ed25519_sign(SEED, REG.pae(REG.PAYLOAD_TYPE, payload)))
    if break_signature:
        signature[0] ^= 1
    keyid = REG.keyid(PUBLIC)
    return {"bundleVersion": REG.BUNDLE_VERSION,
            "envelope": {"payloadType": REG.PAYLOAD_TYPE, "payload": base64.b64encode(payload).decode(),
                         "signatures": [{"keyid": keyid, "sig": base64.b64encode(bytes(signature)).decode()}]},
            "verificationMaterial": {"publicKeys": [{"keyid": keyid, "alg": "ed25519", "publicKeyHex": PUBLIC.hex()}]},
            "timeEvidence": []}


def reviewers(key=PUBLIC):
    """A registration trust policy that lists only the keys whose decisions count here."""
    return {"quorum": 1, "timeRoots": [], "trustedKeys": [D.sha(key)], "recoveryKeys": [], "revocationData": [],
            "compromiseLookbackSeconds": 0, "verificationTime": NOW}


# ---------------------------------------------------------------- the cases

def quiet_cases():
    def quiet(name, description, value, states=("applies",), places=(PAD_PLACE,), covers=None, **more):
        case("quiet", name, description, value, states, places, {0: 0} if covers is None else covers, **more)

    quiet("vendored-dependency", "A vendored file: the match is quiet, and still counted and listed.", listing(VENDORED))
    quiet("vendored-with-late-end", "An end date is optional for this kind, and may be far away.",
          listing(VENDORED | {"expiresAt": "2031-12-01T00:00:00Z"}))
    quiet("own-origin", "The reviewer's own earlier code, with the commit it came from.", listing(OWN))
    quiet("own-origin-without-commit", "The commit is optional.", listing(CLAMP_OWN), places=(CLAMP_PLACE,))
    quiet("reviewed", "Reviewed, with a reason and an end date.", listing(REVIEWED))
    quiet("edited-above", "An edit outside the matched lines moves them. They are unchanged, so the decision still fits.",
          listing(VENDORED), places=(place(file="pad-edited-above.go", lines=[6, 12], reference_lines=SPAN),))
    quiet("one-of-two", "A decision covers its own match only. Both are counted.", listing(VENDORED),
          places=(PAD_PLACE, CLAMP_PLACE))
    quiet("same-reference-lines-in-two-files", "Two reference files hold the same lines. Both matches are listed.",
          listing(VENDORED), places=(PAD_PLACE, place(reference_path="old/pad.go")), covers={0: 0, 1: 0})
    quiet("quiet-but-incomplete", "An undecided file pair is never covered, and a look is still suggested.",
          listing(VENDORED), incomplete=1)
    brackets = "app/[id]/pad*.go"
    quiet("special-characters-in-path", "Brackets and a star in a file name stand for themselves.",
          listing(changed(VENDORED, "project.path", brackets)), places=(place(brackets), place("app/i/pad1.go")))
    quiet("scoped-package", "Package names may have a scope and capital letters.",
          listing(changed(VENDORED, "decision.package.name", "@Example/str-util")))
    quiet("file-not-checked", "A decision about a file this check did not read is said to be not checked.",
          listing(VENDORED, CLAMP_OWN), ("applies", "file-not-checked"))
    for name, path in (("star-is-not-a-wildcard", "vendor/*"), ("folder-covers-nothing", "vendor/strutil")):
        quiet(name, "An entry names one file. No file with this name was read, so it covers nothing.",
              listing(changed(VENDORED, "project.path", path)), ("file-not-checked",), covers={})
    quiet("no-list", "Without a list every match is open.", None, (), covers={}, used="none")
    quiet("already-on-base", "With a base commit, a decision that was there before the change counts.",
          listing(VENDORED), change=(0, 0), baseList=listing(VENDORED))
    quiet("removed-in-change", "A decision the change removes no longer counts, and the removal is reported.",
          listing(), (), covers={}, change=(0, 1), baseList=listing(VENDORED))
    for name, text, outcome, more in (
            ("signed-by-a-listed-reviewer", "Signed by a key the receiver lists as a reviewer.", "valid-trusted",
             {"reviewers": reviewers(), "signatureRequired": True}),
            ("signed-reviewers-not-supplied", "The signature is valid. Nobody said whose signatures count, so that is reported.",
             "valid-signer-not-checked", {})):
        quiet(name, text, listing(VENDORED), **more)
        GROUPS["quiet"][-1]["signature"] = signed(listing(VENDORED))
        GROUPS["quiet"][-1]["expected"]["signature"] = outcome


def returned_cases():
    def back(name, description, state, where=None, value=VENDORED, **more):
        case("returned", name, description, listing(value), (state,), (where or PAD_PLACE,), **more)

    for name, text, file in (
            ("project-line-changed", "One matched line was edited.", "pad-line-changed.go"),
            ("project-comment-added", "Only a comment was added to a matched line. The tokens are the same; the bytes are not.",
             "pad-comment-added.go"),
            ("project-reindented", "Only the indentation changed.", "pad-reindented.go"),
            ("project-variable-renamed", "Only a name changed.", "pad-renamed.go"),
            ("project-line-endings", "Only the line endings changed.", "pad-crlf.go")):
        back(name, text, "project-lines-changed", place(file=file))
    back("reference-line-changed", "The reference side was edited.", "reference-lines-changed", place(reference="pad-reference-changed.go"))
    back("reference-reindented", "Only the reference's indentation changed.", "reference-lines-changed",
         place(reference="pad-reference-reindented.go"))
    back("both-sides-changed", "Neither side has the lines that were reviewed.", "no-such-match",
         place(file="pad-renamed.go", reference="pad-reference-changed.go"))
    back("match-grew", "The match now takes in one more line on each side.", "no-such-match", place(lines=[3, 10]))
    back("match-shrank", "A change of settings or of the common-code list left a smaller match.", "no-such-match", place(lines=[4, 9]))
    back("match-gone", "The file was checked and no longer matches. The left-over decision is reported.", "no-such-match",
         CLAMP_PLACE, checked=["src/clamp.py", "vendor/strutil/pad.go"])
    back("file-moved", "The same bytes at another path are not covered.", "no-such-match", place("lib/strutil/pad.go"),
         checked=["lib/strutil/pad.go", "vendor/strutil/pad.go"])
    case("returned", "copied-within-the-file", "The reviewed lines now stand twice in the file. Neither copy is covered.",
         listing(VENDORED), ("several-places",), (place(file="pad-twice.go"), place(file="pad-twice.go", lines=[12, 18], reference_lines=SPAN)))
    back("expired", "The end date has passed.", "expired", value=REVIEWED, as_of="2027-06-01T00:00:00Z")
    back("dated-in-future", "The decision claims a later time than the check's.", "dated-in-future", as_of="2026-11-30T00:00:00Z")
    back("proposed-in-change", "The change that brings the match also brings the decision. It does not count until it is on the base.",
         "proposed-in-change", change=(1, 0), baseList=None)
    back("edited-in-change", "The change edits an existing decision. The edited one does not count yet.", "proposed-in-change",
         change=(1, 1), baseList=listing(OWN))
    back("base-list-unreadable", "A base list that cannot be used counts for nothing.", "proposed-in-change",
         change=(1, 0), baseListText="{")
    back("reason-quotes-source", "The reason repeats a matched line.", "reason-quotes-source",
         value=changed(REVIEWED, "decision.reason", "We looked at missing := width - len([]rune(text)) and agreed."))


def refused_cases():
    def no(name, description, code, value, **more):
        case("refused", name, description, value, used=f"refused: {code}", signature="not-used", **more)

    for path in ("decisionsVersion", "notice", "decisions"):
        no(f"missing-{path}", f"Required member {path} removed.", "list-shape", changed(listing(VENDORED), path, DROP))
    for base, paths in (
            (VENDORED, ("project", "project.path", "project.lines", "project.linesSha256", "reference", "reference.linesSha256",
                        "decision", "decision.kind", "decision.package", "decision.package.name", "decision.package.version",
                        "decidedBy", "decidedAt")),
            (REVIEWED, ("decision.reason", "expiresAt"))):
        for path in paths:
            no(f"missing-{path}", f"Required member {path} removed.", "list-shape", listing(changed(base, path, DROP)))

    for name, text, base, path, value in (
            ("unknown-kind", "A kind this version does not have.", VENDORED, "decision", {"kind": "cleared"}),
            ("verdict-field", "There is no field for a verdict.", VENDORED, "decision.permitted", True),
            ("reference-path", "The reference's file names stay out of the list.", VENDORED, "reference.path", "lib/pad.go"),
            ("reason-too-long", "301 characters.", REVIEWED, "decision.reason", "a reason " * 33 + "long"),
            ("reason-too-short", "Two characters explain nothing.", REVIEWED, "decision.reason", "ok"),
            ("reason-two-lines", "A reason is one line.", REVIEWED, "decision.reason", "Looked at it twice.\nStill fine."),
            ("reason-hidden-direction", "A character that reorders the text on screen.", REVIEWED, "decision.reason",
             "Looked at \u202etwice with the team."),
            ("reason-on-vendored", "Only the reviewed kind has free text.", VENDORED, "decision.reason", REASON),
            ("digest-upper-case", "Digests are lower case.", VENDORED, "reference.linesSha256",
             VENDORED["reference"]["linesSha256"].upper()),
            ("path-absolute", "A path is relative to the project folder.", VENDORED, "project.path", "/vendor/pad.go"),
            ("path-parent", "A path stays inside the project folder.", VENDORED, "project.path", "vendor/../pad.go"),
            ("path-trailing-slash", "An entry names a file, never a folder.", VENDORED, "project.path", "vendor/strutil/"),
            ("path-trailing-newline", "No control characters.", VENDORED, "project.path", "vendor/strutil/pad.go\n"),
            ("lines-reversed", "The first line comes first.", VENDORED, "project.lines", [10, 4]),
            ("decided-by-email", "A handle, not an email address.", VENDORED, "decidedBy", "reviewer@example.invalid"),
            ("decided-at-no-such-day", "30 February.", VENDORED, "decidedAt", "2026-02-30T09:00:00Z")):
        no(name, text, "list-shape", listing(changed(base, path, value)))
    no("version-unknown", "Another version of the list.", "list-shape",
       changed(listing(VENDORED), "decisionsVersion", "traceweave-review-decisions-draft-2"))
    no("notice-changed", "The fixed text was edited.", "list-shape", changed(listing(VENDORED), "notice", "All matches are resolved."))

    no("expires-before-decided", "The end date comes first.", "expiry-out-of-range",
       listing(changed(VENDORED, "expiresAt", "2026-11-01T00:00:00Z")))
    no("reviewed-too-long", "A reviewed decision lasts at most 366 days.", "expiry-out-of-range",
       listing(changed(REVIEWED, "expiresAt", "2028-01-01T00:00:00Z")))
    for name, text, reason in (
            ("reason-verdict", "A decision is not a clearance.", "Cleared by the legal team in December."),
            ("reason-not-copied", "A reviewer's note does not settle this.", "This was not copied, both teams agree."),
            ("reason-licence-verdict", "Nor this.", "The package is licensed for our use."),
            ("reason-secret-like", "A long unbroken string looks like a key or token.",
             "Agreed with the owner, access token " + "0123456789abcdef" * 2),
            ("reason-blank", "Spaces do not count towards the minimum.", "fine            ")):
        no(name, text, "reason-not-allowed", listing(changed(REVIEWED, "decision.reason", reason)))
    no("one-bad-entry", "One bad entry makes the whole list unusable, so the good one covers nothing either.", "list-shape",
       listing(CLAMP_OWN, changed(VENDORED, "decidedBy", DROP)), places=(PAD_PLACE, CLAMP_PLACE))
    no("same-match-twice", "Two decisions about one match.", "duplicate-binding", listing(VENDORED, OWN))
    text = D.dump(listing(VENDORED)).decode()
    no("duplicate-key", "The same member twice.", "duplicate-key",
       text.replace('"decidedBy": "reviewer-a",', '"decidedBy": "reviewer-a", "decidedBy": "reviewer-b",'))
    no("not-json", "A merge conflict left in the file.", "list-not-json", "<<<<<<< ours\n" + text)
    no("fraction", "No fractions or exponents, as in other strict JSON here.", "list-shape", text.replace("4,", "4.0,", 1))

    for name, description, code, bundle, more in (
            ("signature-invalid", "The signature does not verify.", "signature-invalid",
             signed(listing(VENDORED), break_signature=True), {"reviewers": reviewers()}),
            ("signature-of-other-list", "The list was edited after signing.", "signature-of-other-list",
             signed(listing(OWN)), {"reviewers": reviewers()}),
            ("signature-of-other-kind-of-file", "A registration of the same bytes under another name is not a reviewer's signature.",
             "signature-of-other-list", signed(listing(VENDORED), name="release.json"), {"reviewers": reviewers()}),
            ("signer-not-a-reviewer", "The signature is valid, by a key the receiver does not list.", "signer-not-trusted",
             signed(listing(VENDORED)), {"reviewers": reviewers(b"\x01" * 32)}),
            ("signature-required-but-missing", "The receiver asks for a signature and there is none.", "signature-missing",
             None, {"reviewers": reviewers(), "signatureRequired": True}),
            ("signature-required-no-reviewers", "The receiver asks for a signature but names no reviewer.", "reviewers-not-supplied",
             signed(listing(VENDORED)), {"signatureRequired": True}),
            ("reviewers-file-malformed", "The receiver's own list of reviewers cannot be read.", "reviewers-invalid",
             signed(listing(VENDORED)), {"reviewers": {"trustedKeys": "all"}})):
        no(name, description, code, listing(VENDORED), **more)
        if bundle is not None:
            GROUPS["refused"][-1]["signature"] = bundle


def outputs() -> dict[str, bytes]:
    quiet_cases()
    returned_cases()
    refused_cases()
    files = {f"{name}.json": D.dump({"note": FIXTURE_NOTE, "files": FILES, "cases": cases}) for name, cases in GROUPS.items()}
    return files | {"example.review-decisions.json": D.dump(EXAMPLE)}


def main() -> int:
    files = outputs()
    if "--check" in sys.argv[1:]:
        stale = [n for n, data in files.items() if not (HERE / n).is_file() or (HERE / n).read_bytes() != data]
        if stale:
            print("FAIL: not as built: " + ", ".join(stale))
            return 1
    else:
        for name, data in files.items():
            (HERE / name).write_bytes(data)
    print(f"{'PASS' if '--check' in sys.argv[1:] else 'Wrote'}: {len(files)} files, {sum(map(len, GROUPS.values()))} cases")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
