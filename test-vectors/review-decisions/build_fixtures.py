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

FIXTURE_NOTE = "TEST ONLY. Synthetic files and a public test key. Matches and commits are written by hand; no comparison and no Git was run."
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
    "stub.go": "package strutil\n\n// PadLeft comes later.\n",
    "pad-block-below.go": PAD.replace("// PadLeft", "// Width is counted in runes.\n\n// PadLeft"),
    "pad-no-final-newline.go": PAD.rstrip("\n"),
}


def lines_sha(name, span):
    return D.sha(D.matched_lines(FILES[name].encode(), span))


# ---------------------------------------------------------------- entries and lists

PAD_PATH, CLAMP_PATH = "vendor/strutil/pad.go", "src/clamp.py"


def entry(decision, path=PAD_PATH, file="pad.go", reference="pad-reference.go", lines=SPAN, reference_lines=None, **extra):
    return {"project": {"path": path, "lines": lines, "linesSha256": lines_sha(file, lines)},
            "reference": {"linesSha256": lines_sha(reference, reference_lines or lines)},
            "decision": decision, "decidedBy": "reviewer-a", "decidedAt": "2026-12-01T09:00:00Z",
            "expiresAt": "2029-06-01T00:00:00Z"} | extra


def listing(*entries):
    return {"decisionsVersion": "traceweave-review-decisions-draft-1", "notice": NOTICE, "decisions": list(entries)}


PACKAGE = {"kind": "vendored-dependency", "package": {"name": "example.org/strutil", "version": "1.4.0"}}
VENDORED = entry(PACKAGE)
OWN = entry({"kind": "own-origin", "repositoryCommit": "1" * 40})
REASON = "Argument order and early return follow the usual padding idiom; compared with the team on 1 December."
REVIEWED = entry({"kind": "reviewed", "reason": REASON}, expiresAt="2027-06-01T00:00:00Z")
CLAMP_OWN = entry({"kind": "own-origin"}, CLAMP_PATH, "clamp.py", "clamp-reference.py", CLAMP_SPAN, expiresAt="2027-06-01T00:00:00Z")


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


EXAMPLE = listing(changed(CLAMP_OWN, "decision.repositoryCommit", "1" * 40), changed(REVIEWED, "project.path", "src/text/pad.go"), VENDORED)


# ---------------------------------------------------------------- file pairs, commits and cases

def region(lines, reference_lines=None):
    return {"lines": lines, "referenceLines": reference_lines or lines}


def pair(*paths, file="pad.go", reference="pad-reference.go", regions=None, reference_path="lib/strutil-pad.go", **more):
    """Two files that were compared. Project files with the same bytes are one pair with several paths."""
    return {"paths": list(paths or [PAD_PATH]), "file": file, "referencePath": reference_path, "referenceFile": reference,
            "regions": regions or [region(SPAN)]} | more


PAD_PAIR = pair()
CLAMP_PAIR = pair(CLAMP_PATH, file="clamp.py", reference="clamp-reference.py", regions=[region(CLAMP_SPAN)], reference_path="lib/clamp-number.py")


def commit(value, files=None, **more):
    return {"list": value, "files": {PAD_PATH: "pad.go"} if files is None else files} | more


def open_at(path=PAD_PATH, lines=SPAN):
    return {"path": path, "lines": lines, "state": "open"}


def quiet_at(path=PAD_PATH, lines=SPAN, decision=0):
    return {"path": path, "lines": lines, "state": "quiet", "decision": decision}


def listed(change, value, if_merged=None, match_lines=(SPAN,), agree=True):
    """One changed decision, as the output must show it."""
    shown = {} if if_merged is None else {"ifMerged": if_merged, "matchLines": list(match_lines), "linesAgree": agree}
    return {"change": change, "entry": value} | shown


GROUPS = {name: [] for name in D.GROUPS}


def case(group, name, description, value, states, places, pairs=(PAD_PAIR,), *, used="used", signature="not-supplied",
         merged=None, incomplete=0, changes=(), base="read", look=None, **inputs):
    """states: the outcome of each decision. places: every match the output lists. changes: the changed decisions."""
    opened = sum(p["state"] == "open" for p in places)
    change = "change" in inputs
    expected = {"list": used, "signature": signature, "merged": merged or ("checked" if change else "not-checked"),
                "decisions": list(states), "places": list(places),
                "matches": {"total": len(places), "open": opened, "quiet": len(places) - opened}, "incomplete": incomplete}
    if change and merged != "private-list":
        expected |= {"baseList": base, "changedDecisions": list(changes)}
    expected["reviewSuggested"] = bool(opened or incomplete or changes or used.startswith("refused")) if look is None else look
    given = {"listText": value} if isinstance(value, str) else {"list": value}
    checked = inputs.pop("checked", None) or sorted({path for p in pairs for path in p["paths"]})
    GROUPS[group].append({"id": name, "description": description, **given, "asOf": inputs.pop("as_of", NOW),
                          "filesChecked": checked, "pairs": list(pairs), **inputs, "expected": expected})


def view(merge_base, lines=None, tip=None, older=(), complete=True):
    """The view of a change: what it touches, its merge base, and the base branch from its tip backwards."""
    return {"change": {"lines": lines or {}, "mergeBase": merge_base},
            "history": {"complete": complete, "commits": [tip or {k: merge_base[k] for k in merge_base if k != "signed"}, *older]}}


# ---------------------------------------------------------------- the signature: an ordinary registration of the list file

SEED = hashlib.sha256(b"traceweave review decisions fixture reviewer test key; public; never use").digest()
PUBLIC = REG.ed25519_public(SEED)
NONCE = hashlib.sha256(b"traceweave review decisions fixture nonce; public; never use").hexdigest()


def signed(value, name=D.LIST_NAME, break_signature=False):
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
    def quiet(name, description, value, states=("applies",), places=None, pairs=(PAD_PAIR,), **more):
        case("quiet", name, description, value, states, [quiet_at()] if places is None else places, pairs, **more)

    quiet("vendored-dependency", "A vendored file: the match is quiet, and still counted and listed.", listing(VENDORED))
    quiet("own-origin", "The reviewer's own earlier code, with the commit it came from.", listing(OWN))
    quiet("own-origin-without-commit", "Without a commit, own code ends within 366 days.", listing(CLAMP_OWN),
          places=[quiet_at(CLAMP_PATH, CLAMP_SPAN)], pairs=(CLAMP_PAIR,))
    quiet("reviewed", "Reviewed, with a reason.", listing(REVIEWED))
    quiet("longest-terms", "An end date exactly 1096 and exactly 366 days away.", listing(
        changed(CLAMP_OWN, "expiresAt", "2027-12-02T09:00:00Z"), changed(VENDORED, "expiresAt", "2029-12-01T09:00:00Z")),
        ("applies", "applies"), [quiet_at(CLAMP_PATH, CLAMP_SPAN), quiet_at(decision=1)], (CLAMP_PAIR, PAD_PAIR))
    quiet("edited-above", "An edit well away from the match moves it. The lines are unchanged, so the decision still fits.",
          listing(VENDORED), places=[quiet_at(lines=[6, 12])], pairs=(pair(file="pad-edited-above.go", regions=[region([6, 12], SPAN)]),))
    quiet("no-final-line-feed", "A matched last line without a line feed has other bytes than one with it, and its own decision.",
          listing(entry(PACKAGE, file="pad-no-final-newline.go")), pairs=(pair(file="pad-no-final-newline.go"),))
    quiet("one-of-two", "A decision covers its own match only. Both are counted.", listing(VENDORED),
          places=[open_at(CLAMP_PATH, CLAMP_SPAN), quiet_at()], pairs=(PAD_PAIR, CLAMP_PAIR))
    quiet("same-reference-lines-in-two-files", "Two reference files hold the same lines. Both matches are listed.",
          listing(VENDORED), places=[quiet_at(), quiet_at()], pairs=(PAD_PAIR, pair(reference_path="old/strutil-pad.go")))
    quiet("incomplete-elsewhere", "Another file pair is undecided, so a look is still suggested.", listing(VENDORED),
          pairs=(PAD_PAIR, CLAMP_PAIR | {"undecided": True, "regions": []}), incomplete=1)
    brackets = "app/[id]/pad*.go"
    quiet("special-characters-in-path", "Brackets and a star in a file name stand for themselves.",
          listing(changed(VENDORED, "project.path", brackets)), places=[quiet_at(brackets), open_at("app/i/pad1.go")],
          pairs=(pair(brackets, "app/i/pad1.go"),))
    quiet("scoped-package", "Package names may have a scope and capital letters, and a version may be long.",
          listing(changed(VENDORED, "decision.package", {"name": "@Example/str-util", "version": "v0.0.0-20260101120000-abcdefabcdef"})))
    quiet("file-not-checked", "A decision about a file this check did not read is said to be not checked.",
          listing(CLAMP_OWN, VENDORED), ("file-not-checked", "applies"), places=[quiet_at(decision=1)])
    for name, path in (("star-is-not-a-wildcard", "vendor/*"), ("folder-covers-nothing", "vendor/strutil")):
        quiet(name, "An entry names one file. No file with this name was read, so it covers nothing.",
              listing(changed(VENDORED, "project.path", path)), ("file-not-checked",), [open_at()])
    quiet("no-list", "Without a list every match is open.", None, (), [open_at()], used="none")

    # Identical files
    quiet("identical-copies", "The project check groups identical files and names the first path. The decision is about the second.",
          listing(VENDORED), places=[open_at("aaa/pad.go"), quiet_at(), open_at("zzz/pad.go")],
          pairs=(pair("aaa/pad.go", PAD_PATH, "zzz/pad.go"),))
    quiet("identical-copy-sorts-later", "The decision is about the first path of the group. The new copy is open.",
          listing(VENDORED), places=[quiet_at(), open_at("zzz/pad.go")], pairs=(pair(PAD_PATH, "zzz/pad.go"),))
    quiet("identical-copy-in-change", "The same new copy in the view of the change that adds it.", listing(VENDORED), ("applies",),
          [open_at("zzz/pad.go")], (pair(PAD_PATH, "zzz/pad.go"),), **view(commit(listing(VENDORED)), {"zzz/pad.go": [[1, 10]]}))

    # Joining regions
    zigzag = [region([5, 5], [4, 5]), region([5, 6], [8, 10]), region([6, 9], [4, 8])]
    for name, order in (("regions-joined", zigzag), ("regions-joined-in-another-order", zigzag[::-1])):
        quiet(name, "Three regions become one place, in any order. The first overlaps the others only once those are joined.",
              listing(entry(PACKAGE, lines=[5, 9], reference_lines=[4, 10])), places=[quiet_at(lines=[5, 9])], pairs=(pair(regions=order),))
    quiet("regions-apart", "Regions that overlap on one side only stay two places.",
          listing(entry(PACKAGE, lines=[4, 6], reference_lines=[4, 6])), places=[quiet_at(lines=[4, 6]), open_at(lines=[5, 7])],
          pairs=(pair(regions=[region([4, 6]), region([5, 7], [8, 10])]),))

    # The history of the list
    quiet("added-with-the-lines", "One change brought the lines and the decision, and its page showed both. After the merge it counts.",
          listing(VENDORED), history={"complete": True, "commits": [commit(listing(VENDORED)), commit(None, {})]})
    quiet("added-after-the-lines", "The decision came later than the lines. Commits older than that need not be there.",
          listing(VENDORED), history={"complete": False, "commits": [commit(listing(VENDORED)), commit(listing()), ]})
    quiet("oldest-commit-of-all", "The repository's first commit brought both.", listing(VENDORED),
          history={"complete": True, "commits": [commit(listing(VENDORED))]})
    quiet("not-committed-yet", "A check of the whole project counts a decision just typed, and says merging was not checked.",
          listing(VENDORED), history={"complete": True, "commits": [commit(None)]})
    quiet("re-added-to-accept-it", "A decision that came before the lines was given a new date afterwards. That is a new decision.",
          listing(VENDORED), history={"complete": True, "commits": [
              commit(listing(VENDORED)), commit(listing(changed(VENDORED, "decidedAt", "2026-11-01T09:00:00Z"))),
              commit(listing(changed(VENDORED, "decidedAt", "2026-11-01T09:00:00Z")), {})]})
    quiet("moved-within-the-file", "Git shows the moved lines as added. The merge base has them, and so does the decision.",
          listing(VENDORED), places=[quiet_at(lines=[6, 12])],
          pairs=(pair(file="pad-block-below.go", regions=[region([6, 12], SPAN)]),), **view(commit(listing(VENDORED)), {PAD_PATH: [[3, 12]]}))
    quiet("change-elsewhere", "The change touches neither the list nor the match, so it lists neither.", listing(VENDORED),
          ("file-not-checked",), [], (), checked=["README.md"], **view(commit(listing(VENDORED))))
    for name, text, value in (("removed-in-change", "The change removes a decision. The output names it and asks for a look.", listing()),
                              ("list-deleted-in-change", "Deleting the list removes every decision in it.", None)):
        quiet(name, text, value, (), [], (), used="none" if value is None else "used", checked=[PAD_PATH],
              changes=[listed("removed", VENDORED)], **view(commit(listing(VENDORED))))

    # The list's place, and the signature
    quiet("private-list", "A list the person running the check keeps outside the repository. Nothing in Git speaks for it.",
          listing(VENDORED), privateList=True, merged="private-list")
    quiet("private-list-in-change", "With a private list the output says so instead of naming changed decisions.", listing(VENDORED),
          privateList=True, merged="private-list", **view(commit(None), {PAD_PATH: [[4, 10]]}))
    quiet("signed-by-a-listed-reviewer", "Signed by a key the receiver lists as a reviewer.", listing(VENDORED),
          signature="valid-trusted", reviewers=reviewers())
    GROUPS["quiet"][-1]["signature"] = signed(listing(VENDORED))
    quiet("signed-reviewers-not-supplied", "The signature is valid. Nobody said whose signatures count, so that is reported.",
          listing(VENDORED), signature="valid-signer-not-checked")
    GROUPS["quiet"][-1]["signature"] = signed(listing(VENDORED))
    quiet("signature-removed-in-change", "The list was signed on the merge base and no longer is.", listing(VENDORED),
          ("file-not-checked",), [], (), checked=["README.md"], signature="removed-in-change", look=True,
          **view(commit(listing(VENDORED), signed=True)))


def returned_cases():
    def back(name, description, state, pairs=(PAD_PAIR,), places=None, value=VENDORED, **more):
        case("returned", name, description, listing(value), (state,), [open_at()] if places is None else places, pairs, **more)

    for name, text, file in (
            ("project-line-changed", "One matched line was edited.", "pad-line-changed.go"),
            ("project-comment-added", "Only a comment was added to a matched line. The tokens are the same; the bytes are not.",
             "pad-comment-added.go"),
            ("project-reindented", "Only the indentation changed.", "pad-reindented.go"),
            ("project-variable-renamed", "Only a name changed.", "pad-renamed.go"),
            ("project-line-endings", "Only the line endings changed.", "pad-crlf.go"),
            ("final-line-feed-removed", "The matched last line lost its line feed.", "pad-no-final-newline.go")):
        back(name, text, "project-lines-changed", (pair(file=file),))
    for name, text, file in (("reference-line-changed", "The reference side was edited.", "pad-reference-changed.go"),
                             ("reference-reindented", "Only the reference's indentation changed.", "pad-reference-reindented.go")):
        back(name, text, "reference-lines-changed", (pair(reference=file),))
    back("both-sides-changed", "Neither side has the lines that were reviewed.", "no-such-match",
         (pair(file="pad-renamed.go", reference="pad-reference-changed.go"),))
    for name, text, lines in (("match-grew", "An edit right beside a match can move its first or last line.", [3, 10]),
                              ("match-shrank", "Other settings or another common-code list left a smaller match.", [4, 9])):
        back(name, text, "no-such-match", (pair(regions=[region(lines)]),), [open_at(lines=lines)])
    back("match-gone", "The file was checked and no longer matches. The left-over decision is reported.", "no-such-match",
         (CLAMP_PAIR,), [open_at(CLAMP_PATH, CLAMP_SPAN)], checked=[CLAMP_PATH, PAD_PATH])
    back("file-moved", "The same bytes at another path are not covered.", "no-such-match", (pair("lib/strutil/pad.go"),),
         [open_at("lib/strutil/pad.go")], checked=["lib/strutil/pad.go", PAD_PATH])
    back("copied-within-the-file", "The reviewed lines now stand twice in the file. Neither copy is covered.", "several-places",
         (pair(file="pad-twice.go", regions=[region(SPAN), region([12, 18], SPAN)]),), [open_at(), open_at(lines=[12, 18])])
    back("listed-match-in-undecided-pair", "The pair has a listed match and is undecided too. The match stays open.", "pair-undecided",
         (PAD_PAIR | {"undecided": True},), incomplete=1)
    back("expired", "The end date has passed, to the second.", "expired", value=REVIEWED, as_of="2027-06-01T00:00:00Z")
    back("dated-in-future", "The decision claims a later time than the check's.", "dated-in-future", as_of="2026-11-30T00:00:00Z")
    for name, text, reason in (
            ("reason-quotes-source", "The reason repeats a matched line.", "We looked at missing := width - len([]rune(text)) and agreed."),
            ("reason-names-reference-file", "The reason names the reference file.", "Same helper as strutil-pad.go, seen by the team.")):
        back(name, text, "reason-discloses", value=changed(REVIEWED, "decision.reason", reason))

    # A change and its own decisions
    touched = {PAD_PATH: [[1, 10]]}
    back("proposed-in-change", "The change brings the match and its decision. The match is open and the decision is named beside it.",
         "proposed-in-change", changes=[listed("added", VENDORED, "applies")], base="none", **view(commit(None, {}), touched))
    back("decision-only-change", "The change only adds a decision about an old match. Nothing else changed, yet it is named and a look is asked for.",
         "proposed-in-change", places=[], changes=[listed("added", VENDORED, "applies")], **view(commit(listing())))
    back("decision-without-a-file", "The change only adds a decision for a file that does not exist.", "proposed-in-change", (), [],
         checked=["README.md"], changes=[listed("added", VENDORED, "file-not-checked", (), False)], **view(commit(listing(), {})))
    back("edited-in-change", "The change edits a decision. The edited one does not count yet.", "proposed-in-change", places=[],
         changes=[listed("edited", VENDORED, "applies")], **view(commit(listing(OWN))))
    later = changed(VENDORED, "expiresAt", "2029-07-01T00:00:00Z")
    back("end-date-moved-in-change", "Only the end date was edited. That is an edit like any other.", "proposed-in-change", places=[],
         value=later, changes=[listed("edited", later, "applies")], **view(commit(listing(VENDORED))))
    wrong = changed(VENDORED, "project.lines", [1, 2])
    back("lines-member-disagrees", "The entry says lines 1 to 2; its digest is that of lines 4 to 10. The output shows both.",
         "proposed-in-change", places=[], value=wrong, changes=[listed("added", wrong, "applies", agree=False)], **view(commit(listing())))
    back("guess-with-reference-hidden", "With the reference hidden, an unmerged entry gets no answer about the reference.",
         "proposed-in-change", places=[], referenceHidden=True, changes=[listed("added", VENDORED)], **view(commit(listing())))
    back("base-list-unreadable", "A base list that cannot be used counts for nothing, and the output says so.", "proposed-in-change",
         places=[], changes=[listed("added", VENDORED, "applies")], base="unreadable",
         **view({"listText": "{", "files": {PAD_PATH: "pad.go"}}))
    regions = [region([4, 7]), region([6, 10])]
    back("same-lines-in-both-views", "The change touches only the second of two overlapping regions. The match keeps its first line.",
         "proposed-in-change", (pair(regions=regions),), changes=[listed("added", VENDORED, "applies")],
         **view(commit(listing(), {PAD_PATH: "stub.go"}), {PAD_PATH: [[10, 10]]}))

    # Planted decisions
    planted = commit(listing(VENDORED), {})
    back("planted-before-the-file", "An earlier change added the decision, this one adds the file.", "lines-new-in-change",
         **view(planted, touched))
    back("planted-before-the-lines", "The file was there, with other lines.", "lines-new-in-change",
         **view(commit(listing(VENDORED), {PAD_PATH: "pad-renamed.go"}), touched))
    back("planted-then-merged", "Both changes are merged. The decision is older than the lines, so it still covers nothing.",
         "lines-not-there-when-added", history={"complete": True, "commits": [commit(listing(VENDORED)), planted, commit(None, {})]})
    back("planted-then-merged-in-change", "The same, in the view of a later change that moves the lines.", "lines-not-there-when-added",
         (pair(file="pad-block-below.go", regions=[region([6, 12], SPAN)]),), [open_at(lines=[6, 12])],
         **view(commit(listing(VENDORED)), {PAD_PATH: [[3, 12]]}, older=(planted,)))
    back("history-cut-off", "A shallow clone does not show when the decision came.", "history-missing",
         history={"complete": False, "commits": [commit(listing(VENDORED))]})

    # Which commit's list counts
    moved = {"pairs": (pair(file="pad-block-below.go", regions=[region([6, 12], SPAN)]),), "places": [open_at(lines=[6, 12])]}
    back("never-on-base-branch", "The merge base lies inside a merged branch that added the decision and took it out again.",
         "not-on-base-branch", **moved, **view(commit(listing(VENDORED)), {PAD_PATH: [[3, 12]]}, tip=commit(listing())))
    back("withdrawn-on-base-branch", "The base branch edited the decision after this branch began.", "not-on-base-branch",
         **moved, **view(commit(listing(VENDORED)), {PAD_PATH: [[3, 12]]}, tip=commit(listing(OWN)), older=(commit(listing(VENDORED)),)))


def refused_cases():
    def no(name, description, code, value, places=None, pairs=(PAD_PAIR,), **more):
        case("refused", name, description, value, (), [open_at()] if places is None else places, pairs,
             used=f"refused: {code}", signature="not-used", **more)

    for path in ("decisionsVersion", "notice", "decisions"):
        no(f"missing-{path}", f"Required member {path} removed.", "list-shape", changed(listing(VENDORED), path, DROP))
    for base, paths in (
            (VENDORED, ("project", "project.path", "project.lines", "project.linesSha256", "reference", "reference.linesSha256",
                        "decision", "decision.kind", "decision.package", "decision.package.name", "decision.package.version",
                        "decidedBy", "decidedAt", "expiresAt")),
            (REVIEWED, ("decision.reason",))):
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
            ("reason-hidden-hyphen", "A soft hyphen is not visible.", REVIEWED, "decision.reason", "Looked at it twi\u00adce with the team."),
            ("reason-line-separator", "A line separator.", REVIEWED, "decision.reason", "Looked at it twice.\u2028Still fine."),
            ("reason-blank-letter", "A letter that is blank on screen.", REVIEWED, "decision.reason", "Looked at it \u3164 twice."),
            ("reason-on-vendored", "Only the reviewed kind has free text.", VENDORED, "decision.reason", REASON),
            ("digest-upper-case", "Digests are lower case.", VENDORED, "reference.linesSha256",
             VENDORED["reference"]["linesSha256"].upper()),
            ("path-absolute", "A path is relative to the repository root.", VENDORED, "project.path", "/vendor/pad.go"),
            ("path-parent", "A path stays inside the repository.", VENDORED, "project.path", "vendor/../pad.go"),
            ("path-trailing-slash", "An entry names a file, never a folder.", VENDORED, "project.path", "vendor/strutil/"),
            ("path-trailing-newline", "No control characters.", VENDORED, "project.path", "vendor/strutil/pad.go\n"),
            ("path-hidden-direction", "The character rule holds for paths too.", VENDORED, "project.path", "vendor/\u202epad.go"),
            ("lines-reversed", "The first line comes first.", VENDORED, "project.lines", [10, 4]),
            ("decided-by-email", "A handle, not an email address.", VENDORED, "decidedBy", "reviewer@example.invalid"),
            ("decided-by-trailing-newline", "No line feed after the handle.", VENDORED, "decidedBy", "reviewer-a\n"),
            ("decided-at-no-such-day", "30 February.", VENDORED, "decidedAt", "2026-02-30T09:00:00Z"),
            ("expires-at-no-such-hour", "Hour 24.", VENDORED, "expiresAt", "2027-02-20T24:00:00Z")):
        no(name, text, "list-shape", listing(changed(base, path, value)))
    no("version-unknown", "Another version of the list.", "list-shape",
       changed(listing(VENDORED), "decisionsVersion", "traceweave-review-decisions-draft-2"))
    no("notice-changed", "The fixed text was edited.", "list-shape", changed(listing(VENDORED), "notice", "All matches are resolved."))

    for name, text, base, end in (
            ("expires-before-decided", "The end date comes first.", VENDORED, "2026-11-01T00:00:00Z"),
            ("expires-when-decided", "A decision that ends as it begins.", VENDORED, VENDORED["decidedAt"]),
            ("vendored-too-long", "One second more than 1096 days.", VENDORED, "2029-12-01T09:00:01Z"),
            ("own-origin-too-long", "With a commit, 1096 days too.", OWN, "2029-12-01T09:00:01Z"),
            ("own-origin-without-commit-too-long", "Without a commit, one second more than 366 days.", CLAMP_OWN, "2027-12-02T09:00:01Z"),
            ("reviewed-too-long", "One second more than 366 days.", REVIEWED, "2027-12-02T09:00:01Z")):
        no(name, text, "expiry-out-of-range", listing(changed(base, "expiresAt", end)))
    for name, text, reason in (
            ("reason-verdict", "A decision is not a clearance.", "Cleared by the legal team in December."),
            ("reason-approved", "Nor an approval.", "Approved by the legal team in December."),
            ("reason-permitted", "Nor a permission.", "Permitted under the agreement with the vendor."),
            ("reason-licence-verdict", "Nor this.", "The package is licensed for our use."),
            ("reason-not-infringing", "Nor this.", "Both teams say it is not infringing."),
            ("reason-not-copied", "A reviewer's note does not settle this. Two spaces do not hide the words.",
             "This was not  copied, both teams agree."),
            ("reason-was-not-copied-short", "The short form of the same words.", "This wasn't copied, both teams agree."),
            ("reason-email", "No addresses.", "Ask reviewer@example.invalid about this one."),
            ("reason-secret-like", "A long unbroken string looks like a key or token.",
             "Agreed with the owner, access token " + "abcdefgh" * 4),
            ("reason-key-id", "So does a shorter one with letters and digits.", "Agreed with the owner, key EXAMPLE0KEY0ID012345 used."),
            ("reason-blank", "Spaces do not count towards the minimum.", "fine            ")):
        no(name, text, "reason-not-allowed", listing(changed(REVIEWED, "decision.reason", reason)))
    for member in ("name", "version"):
        no(f"package-{member}-secret-like", "A token in place of a package.", "package-not-allowed",
           listing(changed(VENDORED, f"decision.package.{member}", "token_" + "0123456789abcdef" * 2)))
    no("one-bad-entry", "One bad entry makes the whole list unusable, so the good one covers nothing either.", "list-shape",
       listing(CLAMP_OWN, changed(VENDORED, "decidedBy", DROP)), [open_at(CLAMP_PATH, CLAMP_SPAN), open_at()], (PAD_PAIR, CLAMP_PAIR))
    no("same-match-twice", "Two decisions about one match.", "duplicate-binding", listing(VENDORED, OWN))
    text = D.dump(listing(VENDORED)).decode()
    no("duplicate-key", "The same member twice.", "duplicate-key",
       text.replace('"decidedBy": "reviewer-a",', '"decidedBy": "reviewer-a", "decidedBy": "reviewer-b",'))
    no("not-json", "A merge conflict left in the file.", "list-not-json", "<<<<<<< ours\n" + text)
    no("fraction", "No fractions or exponents, as in other strict JSON here.", "list-shape", text.replace("4,", "4.0,", 1))
    no("lone-surrogate", "Half of a character pair is not text.", "list-shape", text.replace("vendor/strutil", "vendor/\\ud800", 1))
    no("refused-in-change", "The change breaks the list. Its old decisions are not reported as removed.", "list-not-json", "{",
       places=[], pairs=(), checked=["README.md"], **view(commit(listing(VENDORED))))

    # The list's place
    root = {"path": D.LIST_NAME, "type": "file"}
    nested = {"path": f"services/api/{D.LIST_NAME}", "type": "file"}
    for name, description, code, value, found, more in (
            ("second-list", "A list in a folder, beside the one at the root.", "second-list", listing(VENDORED), [root, nested], {}),
            ("list-in-a-folder", "A list in a folder, and none at the root.", "second-list", None, [nested], {}),
            ("second-list-other-case", "The same name in other letter case. Some disks would read it as the same file.", "second-list",
             listing(VENDORED), [root, {"path": D.LIST_NAME.upper(), "type": "file"}], {}),
            ("list-is-a-link", "A symbolic link could point anywhere.", "list-not-a-file", listing(VENDORED),
             [{"path": D.LIST_NAME, "type": "symlink"}], {}),
            ("private-and-repository-list", "A private list, and one in the repository.", "second-list", listing(VENDORED), [root],
             {"privateList": True, "merged": "private-list"})):
        no(name, description, code, value, foundLists=found, **more)

    for name, description, code, bundle, policy in (
            ("signature-invalid", "The signature does not verify.", "signature-invalid",
             signed(listing(VENDORED), break_signature=True), reviewers()),
            ("signature-of-other-list", "The list was edited after signing.", "signature-of-other-list", signed(listing(OWN)), reviewers()),
            ("signature-of-other-kind-of-file", "A registration of the same bytes under another name is not a reviewer's signature.",
             "signature-of-other-list", signed(listing(VENDORED), name="release.json"), reviewers()),
            ("signer-not-a-reviewer", "The signature is valid, by a key the receiver does not list.", "signer-not-trusted",
             signed(listing(VENDORED)), reviewers(b"\x01" * 32)),
            ("signature-missing", "The receiver named reviewers and the list is unsigned.", "signature-missing", None, reviewers()),
            ("reviewers-file-malformed", "The receiver's own list of reviewers cannot be read.", "reviewers-invalid",
             signed(listing(VENDORED)), {"trustedKeys": "all"})):
        no(name, description, code, listing(VENDORED), reviewers=policy)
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
