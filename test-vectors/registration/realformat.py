"""Real-format time evidence for the registration fixtures (design draft-3, section 6.5).

Standard library only. A minimal DER reader and writer, X.509 and CMS field access,
RSA PKCS #1 v1.5 (SHA-256) signature verification, RFC 3161 TimeStampResp checks,
and an OpenTimestamps proof reader verified against a local Bitcoin-style header file.

This is research code for checking the committed test vectors in real-format/. It is
not a general certificate-path validator (no name constraints, policy mappings or
revocation fetching) and must not be used as one.

The checker loads this file by path; it is never imported from the current directory.
"""

from __future__ import annotations

import functools
import hashlib
from datetime import timedelta
from fractions import Fraction

SHA256_OID = "2.16.840.1.101.3.4.2.1"
SHA1_OID = "1.3.14.3.2.26"
RSA_OIDS = {"1.2.840.113549.1.1.1", "1.2.840.113549.1.1.11"}
OID_SIGNED_DATA = "1.2.840.113549.1.7.2"
OID_TSTINFO = "1.2.840.113549.1.9.16.1.4"
OID_CONTENT_TYPE = "1.2.840.113549.1.9.3"
OID_MESSAGE_DIGEST = "1.2.840.113549.1.9.4"
OID_SIGNING_CERT = "1.2.840.113549.1.9.16.2.12"
OID_SIGNING_CERT_V2 = "1.2.840.113549.1.9.16.2.47"
OID_EKU = "2.5.29.37"
OID_KP_TIMESTAMPING = "1.3.6.1.5.5.7.3.8"
OID_BASIC_CONSTRAINTS = "2.5.29.19"
OID_KEY_USAGE = "2.5.29.15"
# Extensions this validator understands; an unknown critical extension fails path validation (RFC 5280 4.2).
UNDERSTOOD_EXTENSIONS = {OID_BASIC_CONSTRAINTS, OID_KEY_USAGE, OID_EKU, "2.5.29.14", "2.5.29.35"}
HASHES = {SHA256_OID: hashlib.sha256, "2.16.840.1.101.3.4.2.2": hashlib.sha384, "2.16.840.1.101.3.4.2.3": hashlib.sha512, SHA1_OID: hashlib.sha1}
DIGESTINFO_SHA256 = bytes.fromhex("3031300d060960864801650304020105000420")


class Bad(ValueError):
    """A structural or cryptographic failure, with a code from the design."""

    def __init__(self, code, detail=""):
        super().__init__(f"{code}: {detail}")
        self.code = code


# ------------------------------------------------------------------ DER

class Node:
    """A DER element. A node read from input keeps only the offsets of its contents in that input; the bytes are
    copied the first time `value` is used, so reading is linear in the input's size however deep it nests."""
    __slots__ = ("tag", "_value", "_data", "_start", "_end", "children")

    def __init__(self, tag, value=b"", children=None):
        self.tag, self._value, self._data, self.children = tag, value, None, children

    @classmethod
    def _of(cls, tag, data, start, end):
        node = cls.__new__(cls)
        node.tag, node._value, node._data, node._start, node._end, node.children = tag, None, data, start, end, None
        return node

    @property
    def value(self):
        if self._data is not None:
            self._value = self._data[self._start:self._end]
            self._data = None
        return self._value

    @value.setter
    def value(self, v):
        self._value, self._data = v, None

    @property
    def constructed(self):
        return bool(self.tag & 0x20)

    def __getitem__(self, i):
        return self.children[i]

    def __len__(self):
        return len(self.children)


def _header(data, pos, limit):
    """(tag, content start, content end) of the element at `pos`, which must end by `limit`. Raises Bad."""
    if pos + 2 > limit:
        raise Bad("evidence-shape", "truncated DER")
    tag = data[pos]
    if tag & 0x1F == 0x1F:
        raise Bad("evidence-shape", "high tag numbers are not used here")
    length = data[pos + 1]
    pos += 2
    if length & 0x80:
        n = length & 0x7F
        if n == 0 or n > 4 or pos + n > limit:
            raise Bad("evidence-shape", "bad DER length")
        length = int.from_bytes(data[pos:pos + n], "big")
        if length < 128 or data[pos] == 0:
            raise Bad("evidence-shape", "non-minimal DER length")
        pos += n
    end = pos + length
    if end > limit:
        raise Bad("evidence-shape", "DER length beyond data")
    return tag, pos, end


def _read(data, pos, max_depth=None):
    """The element at `pos` and the position after it. Iterative, so nesting of any depth is read without
    recursion. With `max_depth`, an element nested more than that many levels below the outermost one is
    refused as it is reached."""
    tag, start, end = _header(data, pos, len(data))
    root = Node._of(tag, data, start, end)
    if not tag & 0x20:
        return root, end
    root.children = []
    stack = [(root.children, start, end)]  # (children list being filled, next position, end of contents)
    new = Node.__new__
    while stack:
        siblings, p, stop = stack[-1]
        if p >= stop:
            stack.pop()
            continue
        if p + 2 <= stop and data[p + 1] < 0x80 and data[p] & 0x1F != 0x1F:  # short form, the common case
            ctag, cstart = data[p], p + 2
            cend = cstart + data[p + 1]
            if cend > stop:
                raise Bad("evidence-shape", "DER length beyond data")
        else:
            ctag, cstart, cend = _header(data, p, stop)
        stack[-1] = (siblings, cend, stop)
        child = new(Node)
        child.tag, child._value, child._data, child._start, child._end, child.children = ctag, None, data, cstart, cend, None
        siblings.append(child)
        if max_depth is not None and len(stack) > max_depth:
            raise Bad("evidence-shape", "DER nested too deeply")
        if ctag & 0x20:
            child.children = []
            stack.append((child.children, cstart, cend))
    return root, end


def _level(node):
    """The elements directly inside a constructed node's contents, read one level deep: their own contents are not
    read (a constructed one has no children). Raises Bad unless the contents are a sequence of complete elements."""
    data = node.value
    out, p = [], 0
    while p < len(data):
        tag, start, end = _header(data, p, len(data))
        out.append(Node._of(tag, data, start, end))
        p = end
    return out


STRICT_DER_MAX_DEPTH = 64


def strict_der_ok(data):
    """X.690 strict DER, checked through every nested constructed element, as the verifiers check the whole
    RFC 3161 response and the TSTInfo inside it (design 6.2): one element filling `data`; low tag numbers and
    definite, minimal lengths (_header); a universal tag never number 0, SEQUENCE, SET, EXTERNAL and EMBEDDED PDV
    constructed and every other universal type primitive; BOOLEAN one octet 00 or FF; INTEGER and ENUMERATED
    minimal; NULL empty; OBJECT IDENTIFIER well formed, arcs of any size; BIT STRING with at most 7 unused bits,
    none when empty, all of them zero. Non-universal tags are only parsed. OCTET STRING and BIT STRING contents
    are not descended into. Nesting deeper than 64 levels is refused.
    The check scans offsets in `data` and builds no tree, so it is linear in the size of `data`."""
    limit = len(data)
    try:
        tag, start, end = _header(data, 0, limit)
    except Bad:
        return False
    if end != limit:
        return False
    stack = []  # (position of the next element, end of the parent's contents, depth of the parent's elements)
    depth = 0
    while True:
        if depth > STRICT_DER_MAX_DEPTH:
            return False
        constructed = tag & 0x20
        if not tag & 0xC0:
            num = tag & 0x1F
            if num == 0 or bool(constructed) != (num in (0x08, 0x0B, 0x10, 0x11)):
                return False
            if not constructed:
                size = end - start
                if num == 0x05:
                    ok = size == 0
                elif num == 0x01:
                    ok = size == 1 and data[start] in (0x00, 0xFF)
                elif num in (0x02, 0x0A):
                    ok = der_int_ok(data[start:min(end, start + 2)])
                elif num == 0x06:
                    ok = oid_value_ok(data[start:end])
                elif num == 0x03:
                    ok = size > 0 and data[start] <= 7 and (size > 1 or data[start] == 0) \
                        and not (size > 1 and data[end - 1] & ((1 << data[start]) - 1))
                else:
                    ok = True
                if not ok:
                    return False
        if constructed:
            stack.append((start, end, depth + 1))
        while stack and stack[-1][0] >= stack[-1][1]:
            stack.pop()
        if not stack:
            return True
        p, stop, depth = stack[-1]
        try:
            tag, start, end = _header(data, p, stop)
        except Bad:
            return False
        stack[-1] = (end, stop, depth)


def parse(data):
    node, end = _read(data, 0)
    if end != len(data):
        raise Bad("evidence-shape", "trailing bytes after DER")
    return node


def _len(n):
    if n < 128:
        return bytes([n])
    b = n.to_bytes((n.bit_length() + 7) // 8, "big")
    return bytes([0x80 | len(b)]) + b


def encode(node):
    """DER bytes of a node tree, built without recursion."""
    done = {}  # by node identity; a node may appear more than once in a tree
    stack = [(node, False)]
    while stack:
        n, expanded = stack.pop()
        if id(n) in done:
            continue
        if n.children is None:
            done[id(n)] = bytes([n.tag]) + _len(len(n.value)) + n.value
        elif expanded:
            content = b"".join(done[id(c)] for c in n.children)
            done[id(n)] = bytes([n.tag]) + _len(len(content)) + content
        else:
            stack.append((n, True))
            stack.extend((c, False) for c in reversed(n.children))
    return done[id(node)]


def oid_value_ok(value):
    """Structure of a DER OBJECT IDENTIFIER value, with no limit on arc size: non-empty, no sub-identifier
    starting with 0x80 (non-minimal), and the last sub-identifier terminated (design 6.2, policy OIDs)."""
    if not value:
        return False
    at_start = True
    for byte in value:
        if at_start and byte == 0x80:
            return False
        at_start = not byte & 0x80
    return at_start


_DIGITS_AT_ONCE = 1000  # well under Python's default int/str conversion limit (4,300 digits)
_SMALL = 10 ** _DIGITS_AT_ONCE


def decimal_to_int(digits):
    """A non-negative integer from ASCII decimal digits of any length. Long strings are split in halves, so no
    single int() conversion is longer than _DIGITS_AT_ONCE digits and Python's conversion limit never applies."""
    if len(digits) <= _DIGITS_AT_ONCE:
        return int(digits)
    k = len(digits) // 2
    return decimal_to_int(digits[:-k]) * 10 ** k + decimal_to_int(digits[-k:])


def int_to_decimal(n):
    """The decimal digits of a non-negative integer of any size, by halves as decimal_to_int."""
    if n < _SMALL:
        return str(n)
    k = n.bit_length() * 30103 // 100000 // 2  # half of a lower bound on the digit count, so n >= 10^k
    high, low = divmod(n, 10 ** k)
    return int_to_decimal(high) + int_to_decimal(low).rjust(k, "0")


def fraction_of(digits):
    """The fraction 0.<digits> (non-empty ASCII digits, the last not zero) for the only uses it has: adding
    amounts with at most nine decimal places and rounding up to a whole second, or testing it for zero. Up to
    nine digits it is exact. With more, it is the first nine digits plus half a nanosecond: the true value lies
    strictly between the same two whole nanoseconds (its last digit is not zero), so every such sum rounds up
    to the same second. The verifiers read a fraction the same way, as nanoseconds and whether digits follow;
    no conversion depends on the fraction's length."""
    head = Fraction(int(digits[:9].ljust(9, "0")), 10 ** 9)
    return head + Fraction(1, 2 * 10 ** 9) if len(digits) > 9 else head


MAX_DOTTED_OID_LEN = 1024  # as the verifiers' MAX_DOTTED_OID_LEN (Rust) and maxDottedOIDLen (Go)


def encode_oid(text):
    """DER value bytes of a dotted OID, or None unless the string is canonical: at most 1,024 characters (checked
    before anything is converted), at least two arcs of ASCII digits without leading zeros, a first arc of 0, 1
    or 2, and a second arc below 40 when the first is 0 or 1. Policy OIDs are matched by these bytes (design 6.2
    step 7)."""
    if not isinstance(text, str) or len(text) > MAX_DOTTED_OID_LEN:
        return None
    return encode_oid_any_length(text)


def encode_oid_any_length(text):
    """encode_oid without the length limit, for building test tokens only."""
    if not isinstance(text, str):
        return None
    arcs = text.split(".")
    if len(arcs) < 2 or any(not a or not a.isascii() or not a.isdigit() or (len(a) > 1 and a[0] == "0") for a in arcs):
        return None
    if arcs[0] not in ("0", "1", "2"):
        return None
    first, second = int(arcs[0]), decimal_to_int(arcs[1])
    if first < 2 and second >= 40:
        return None
    out = b""
    for v in [40 * first + second] + [decimal_to_int(a) for a in arcs[2:]]:
        groups = [v & 0x7F]
        v >>= 7
        while v:
            groups.append(0x80 | (v & 0x7F))
            v >>= 7
        out += bytes(reversed(groups))
    return out


OID_SUBID_MAX_BYTES = 64  # longer sub-identifiers are not written in decimal (oid)


def oid(node):
    """The dotted form of an OBJECT IDENTIFIER, for comparing with known OIDs and keying extensions. A value with
    a sub-identifier longer than OID_SUBID_MAX_BYTES bytes is named `der:<hex>` instead: decimal conversion of
    such an arc costs more than linear time, and no OID this checker compares with has one. Distinct values
    keep distinct names, and a `der:` name never equals a dotted OID."""
    if node.tag != 0x06:
        raise Bad("evidence-shape", "expected an OID")
    run = 0
    for byte in node.value:
        run = run + 1 if byte & 0x80 else 0
        if run >= OID_SUBID_MAX_BYTES:
            return "der:" + node.value.hex()
    subids, v = [], 0
    for byte in node.value:
        v = (v << 7) | (byte & 0x7F)
        if not byte & 0x80:
            subids.append(v)
            v = 0
    first = subids[0]
    top = min(first // 40, 2)
    return ".".join(int_to_decimal(x) for x in [top, first - 40 * top] + subids[1:])


def integer(node):
    if node.tag != 0x02:
        raise Bad("evidence-shape", "expected an INTEGER")
    return int.from_bytes(node.value, "big", signed=True)


def gtime(node):
    """GeneralizedTime or UTCTime, rounded UP to the whole second (design N1)."""
    whole, frac = gtime_parts(node)
    return whole + timedelta(seconds=1) if frac else whole


def days_from_civil(y, m, d):
    """Days from 1970-01-01 to a date of the proleptic Gregorian calendar (any year, 0 included)."""
    y -= m <= 2
    era = y // 400
    yoe = y - era * 400
    doy = (153 * (m + (-3 if m > 2 else 9)) + 2) // 5 + d - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    return era * 146097 + doe - 719468


def civil_from_days(z):
    """(year, month, day) of the date `z` days from 1970-01-01."""
    z += 719468
    era = z // 146097
    doe = z - era * 146097
    yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    d = doy - (153 * mp + 2) // 5 + 1
    m = mp + (3 if mp < 10 else -9)
    return yoe + era * 400 + (m <= 2), m, d


@functools.total_ordering
class Instant:
    """A UTC time as whole seconds from 1970-01-01T00:00:00Z, held exactly as an integer, so every date of the
    proleptic Gregorian calendar, year 0000 included, is distinct and ordered. Adding or subtracting a whole
    number of seconds (a timedelta) gives an Instant; subtracting two gives a timedelta."""
    __slots__ = ("seconds",)

    def __init__(self, seconds):
        self.seconds = int(seconds)

    def timestamp(self):
        return self.seconds

    def __eq__(self, other):
        return isinstance(other, Instant) and self.seconds == other.seconds

    def __lt__(self, other):
        if not isinstance(other, Instant):
            return NotImplemented
        return self.seconds < other.seconds

    def __hash__(self):
        return hash(("Instant", self.seconds))

    @staticmethod
    def _whole(delta):
        if delta.microseconds:
            raise ValueError("not a whole number of seconds")
        return delta.days * 86400 + delta.seconds

    def __add__(self, delta):
        if not isinstance(delta, timedelta):
            return NotImplemented
        return Instant(self.seconds + self._whole(delta))

    __radd__ = __add__

    def __sub__(self, other):
        if isinstance(other, Instant):
            return timedelta(seconds=self.seconds - other.seconds)
        if isinstance(other, timedelta):
            return Instant(self.seconds - self._whole(other))
        return NotImplemented

    def strftime(self, fmt):
        """%Y (four digits), %m, %d, %H, %M and %S only."""
        days, rest = divmod(self.seconds, 86400)
        y, m, d = civil_from_days(days)
        fields = {"Y": f"{y:04d}", "m": f"{m:02d}", "d": f"{d:02d}", "H": f"{rest // 3600:02d}",
                  "M": f"{rest // 60 % 60:02d}", "S": f"{rest % 60:02d}"}
        out, i = [], 0
        while i < len(fmt):
            if fmt[i] == "%":
                out.append(fields[fmt[i + 1]])
                i += 2
            else:
                out.append(fmt[i])
                i += 1
        return "".join(out)

    def __repr__(self):
        return f"Instant({self.strftime('%Y-%m-%dT%H:%M:%SZ')})"


def civil_time(base):
    """`YYYYMMDDHHMMSS` as an Instant in the proleptic Gregorian calendar, as the verifiers read it: month
    1-12, a day the month has (year 0 is a leap year), hour below 24, minute and second below 60. Every year
    from 0000 is held exactly. Raises Bad."""
    if len(base) != 14 or not base.isascii() or not base.isdigit():
        raise Bad("evidence-shape", "malformed time")
    y, mo, d, h, mi, sec = int(base[:4]), int(base[4:6]), int(base[6:8]), int(base[8:10]), int(base[10:12]), int(base[12:14])
    leap = y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)
    days = [31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if not 1 <= mo <= 12 or not 1 <= d <= days[mo - 1] or h >= 24 or mi >= 60 or sec >= 60:
        raise Bad("evidence-shape", "time names no valid date")
    return Instant(days_from_civil(y, mo, d) * 86400 + h * 3600 + mi * 60 + sec)


def gtime_parts(node):
    """(the time truncated to the whole second, its fractional part as a Fraction of a second (fraction_of))."""
    text = node.value.decode("ascii")
    if node.tag == 0x17:
        year = int(text[:2])
        text = ("19" if year >= 50 else "20") + text
    elif node.tag != 0x18:
        raise Bad("evidence-shape", "expected a time")
    if not text.endswith("Z"):
        raise Bad("evidence-shape", "time must be UTC")
    base, frac = text[:14], text[14:-1]
    t = civil_time(base)
    if frac:
        if not frac.startswith(".") or not frac[1:].isascii() or not frac[1:].isdigit() or frac.endswith("0"):
            raise Bad("evidence-shape", "bad fractional seconds")
        return t, fraction_of(frac[1:])
    return t, Fraction(0)


# ------------------------------------------------------------------ X.509 and RSA

def _oid_decodable(value):
    """A DER OID value the verifiers decode: well-formed (oid_value_ok) and every sub-identifier below 2^64."""
    if not oid_value_ok(value):
        return False
    v = 0
    for byte in value:
        v = (v << 7) | (byte & 0x7F)
        if v >= 1 << 64:
            return False
        if not byte & 0x80:
            v = 0
    return True


def _cert_oids_decodable(root):
    """The OIDs the verifiers decode when they read a certificate (design 6.2 step 6): the outer and TBS
    signature algorithms, the subject public key algorithm, every extension's extnID, and the purposes inside
    an extended key usage extension. DN attribute types and other extension contents are not decoded."""
    tbs = root[0]
    i = 1 if tbs[0].tag == 0xA0 else 0
    oids = [root[1][0], tbs[i + 1][0], tbs[i + 5][0][0]]
    for child in tbs.children[i + 6:]:
        if child.tag == 0xA3:
            for ext in child[0].children:
                oids.append(ext[0])
                if ext[0].tag == 0x06 and ext[0].value == bytes.fromhex("551d25"):  # 2.5.29.37, extended key usage
                    oids.extend(parse(ext[-1].value).children)
    return all(n.tag == 0x06 and _oid_decodable(n.value) for n in oids)


RSA_MIN_MODULUS_BITS, RSA_MAX_MODULUS_BITS = 2048, 8192


class Cert:
    def __init__(self, der):
        self.der = der
        root = parse(der)
        if not _cert_oids_decodable(root):
            raise Bad("evidence-shape", "a certificate OID the verifiers decode is malformed or has a sub-identifier of 2^64 or more")
        self.tbs_der = encode(root[0])
        tbs = root[0]
        i = 1 if tbs[0].tag == 0xA0 else 0
        self.serial = integer(tbs[i])
        self.serial_der = tbs[i].value
        self.issuer_der = encode(tbs[i + 2])
        self.subject_der = encode(tbs[i + 4])
        validity = tbs[i + 3]
        self.not_before, self.not_after = gtime(validity[0]), gtime(validity[1])
        spki = tbs[i + 5]
        self.key_alg = oid(spki[0][0])
        self.n = self.e = None
        if self.key_alg == "1.2.840.113549.1.1.1":
            rsa = parse(spki[1].value[1:])
            n, e = integer(rsa[0]), integer(rsa[1])
            # As the verifiers: only a 2,048- to 8,192-bit modulus with an odd exponent 3 <= e < 2^32 is used. A
            # key outside these bounds is kept unusable, like a non-RSA key (design 6.2, D7); this also bounds the
            # cost of one signature check.
            if RSA_MIN_MODULUS_BITS <= n.bit_length() <= RSA_MAX_MODULUS_BITS and n > 0 and 3 <= e < 1 << 32 and e & 1:
                self.n, self.e = n, e
        self.sig_alg = oid(root[1][0])
        self.signature = root[2].value[1:]
        self.extensions = {}
        for child in tbs.children[i + 6:]:
            if child.tag == 0xA3:
                for ext in child[0].children:
                    critical = len(ext) == 3 and ext[1].tag == 0x01 and ext[1].value != b"\x00"
                    self.extensions[oid(ext[0])] = (critical, ext[-1].value)

    def sha256(self):
        return hashlib.sha256(self.der).hexdigest()

    def basic_constraints(self):
        """(cA, pathLenConstraint or None); (False, None) when the extension is absent."""
        if OID_BASIC_CONSTRAINTS not in self.extensions:
            return False, None
        seq = parse(self.extensions[OID_BASIC_CONSTRAINTS][1])
        ca, path_len = False, None
        for c in seq.children:
            if c.tag == 0x01:
                ca = c.value != b"\x00"
            elif c.tag == 0x02:
                path_len = integer(c)
        return ca, path_len

    def key_usage(self):
        """Set of bit numbers asserted, or None when the extension is absent (RFC 5280 4.2.1.3)."""
        if OID_KEY_USAGE not in self.extensions:
            return None
        bits = parse(self.extensions[OID_KEY_USAGE][1]).value
        out = set()
        for i, byte in enumerate(bits[1:]):
            for j in range(8):
                if byte & (0x80 >> j):
                    out.add(8 * i + j)
        return out

    def unknown_critical(self):
        return [o for o, (crit, _) in self.extensions.items() if crit and o not in UNDERSTOOD_EXTENSIONS]


MAX_TOKEN_CERTS = 32  # entries in a token's certificates field; more is evidence-shape (design 6.2 step 6)
OID_RSA = bytes.fromhex("2a864886f70d010101")
OID_BC, OID_KU, OID_EKU_DER = bytes.fromhex("551d13"), bytes.fromhex("551d0f"), bytes.fromhex("551d25")


def _uint_ok(value):
    """A minimal, non-negative DER INTEGER value."""
    return der_int_ok(value) and not value[0] & 0x80


def _alg_id_ok(node):
    return node.tag == 0x30 and 1 <= len(node.children) <= 2 and node[0].tag == 0x06 and _oid_decodable(node[0].value)


def _bit_string_ok(value):
    return bool(value) and value[0] <= 7 and not (len(value) == 1 and value[0])


def _cert_time_ok(node):
    """A validity time: UTCTime `YYMMDDHHMMSSZ` (years 1950-2049) or GeneralizedTime `YYYYMMDDHHMMSSZ` naming a
    valid date of the proleptic Gregorian calendar, year 0000 included (civil_time)."""
    try:
        text = node.value.decode("ascii")
    except UnicodeDecodeError:
        return False
    if node.tag == 0x17 and len(text) == 13 and text.endswith("Z"):
        base = ("19" if text[:2].isdigit() and int(text[:2]) >= 50 else "20") + text[:12]
    elif node.tag == 0x18 and len(text) == 15 and text.endswith("Z"):
        base = text[:14]
    else:
        return False
    try:
        civil_time(base)
        return True
    except Bad:
        return False


def cert_profile_ok(node):
    """Whether an entry of a token's certificates field is a well-formed X.509 certificate under the profile
    the verifiers read it with (design 6.2 step 6). See the specification for the list; DN attribute types,
    serial number contents and the contents of extensions other than basicConstraints, keyUsage and extended
    key usage are not decoded."""
    try:
        if node.tag != 0x30 or len(node.children) != 3:
            return False
        tbs, alg, sig = node.children
        if tbs.tag != 0x30 or not _alg_id_ok(alg) or sig.tag != 0x03 or not sig.value or sig.value[0] != 0:
            return False
        f = tbs.children
        version, i = 0, 0
        if f and f[0].tag == 0xA0:
            if len(f[0].children) != 1 or f[0][0].tag != 0x02 or not _uint_ok(f[0][0].value) or int.from_bytes(f[0][0].value, "big") > 2:
                return False
            version, i = int.from_bytes(f[0][0].value, "big"), 1
        if len(f) < i + 6 or f[i].tag != 0x02 or encode(f[i + 1]) != encode(alg):
            return False
        issuer, validity, subject, spki = f[i + 2], f[i + 3], f[i + 4], f[i + 5]
        if issuer.tag != 0x30 or subject.tag != 0x30 or validity.tag != 0x30 or len(validity.children) != 2 \
                or not all(_cert_time_ok(t) for t in validity.children):
            return False
        if spki.tag != 0x30 or len(spki.children) != 2 or spki[1].tag != 0x03 or not _alg_id_ok(spki[0]) or not _bit_string_ok(spki[1].value):
            return False
        if spki[0][0].value == OID_RSA:
            if len(spki[0].children) != 2 or encode(spki[0][1]) != b"\x05\x00" or spki[1].value[0] != 0:
                return False
            key = parse(spki[1].value[1:])
            if key.tag != 0x30 or len(key.children) != 2 or any(k.tag != 0x02 or not _uint_ok(k.value) or not any(k.value) for k in key.children):
                return False
        rest = f[i + 6:]
        for tag in (0x81, 0x82):
            if rest and rest[0].tag == tag:
                if version < 1:
                    return False
                rest = rest[1:]
        if rest:
            if len(rest) != 1 or rest[0].tag != 0xA3 or version != 2 or len(rest[0].children) != 1:
                return False
            exts = rest[0][0]
            if exts.tag != 0x30 or not exts.children:
                return False
            seen = set()
            for ext in exts.children:
                if ext.tag != 0x30 or not 2 <= len(ext.children) <= 3 or ext[0].tag != 0x06 or not _oid_decodable(ext[0].value):
                    return False
                if ext[0].value in seen:
                    return False
                seen.add(ext[0].value)
                if len(ext.children) == 3 and (ext[1].tag != 0x01 or ext[1].value != b"\xff"):
                    return False
                value = ext[-1]
                if value.tag != 0x04:
                    return False
                if ext[0].value == OID_BC:
                    bc = parse(value.value)
                    if bc.tag != 0x30:
                        return False
                    k = 0
                    if k < len(bc.children) and bc[k].tag == 0x01:
                        if bc[k].value != b"\xff":
                            return False
                        k += 1
                    if k < len(bc.children) and bc[k].tag == 0x02:
                        if not _uint_ok(bc[k].value) or len(bc[k].value.lstrip(b"\x00")) > 8:
                            return False
                        k += 1
                    if k != len(bc.children):
                        return False
                elif ext[0].value == OID_KU:
                    ku = parse(value.value)
                    if ku.tag != 0x03 or not _bit_string_ok(ku.value):
                        return False
                elif ext[0].value == OID_EKU_DER:
                    eku = parse(value.value)
                    if eku.tag != 0x30 or not eku.children or any(o.tag != 0x06 or not _oid_decodable(o.value) for o in eku.children):
                        return False
        return True
    except (Bad, IndexError, TypeError, ValueError):
        return False


def rsa_verify(n, e, message, signature):
    if n is None:
        raise Bad("unsupported-algorithm", "only RSA keys are supported by this checker (design 6.2, D7)")
    k = (n.bit_length() + 7) // 8
    if len(signature) != k or int.from_bytes(signature, "big") >= n:
        return False
    m = pow(int.from_bytes(signature, "big"), e, n).to_bytes(k, "big")
    t = DIGESTINFO_SHA256 + hashlib.sha256(message).digest()
    return m == b"\x00\x01" + b"\xff" * (k - len(t) - 3) + b"\x00" + t


def cert_signed_by(cert, issuer):
    if cert.issuer_der != issuer.subject_der:
        return False
    if cert.sig_alg != "1.2.840.113549.1.1.11" or issuer.n is None:
        raise Bad("unsupported-algorithm", "only sha256WithRSAEncryption certificate signatures are supported (D7)")
    return rsa_verify(issuer.n, issuer.e, cert.tbs_der, cert.signature)


def eku_is_timestamping_only_and_critical(cert):
    if OID_EKU not in cert.extensions:
        return False
    critical, value = cert.extensions[OID_EKU]
    purposes = [oid(c) for c in parse(value).children]
    return critical and purposes == [OID_KP_TIMESTAMPING]


# ------------------------------------------------------------------ RFC 3161

def der_int_ok(value):
    """A minimal two's-complement DER INTEGER value (X.690 8.3)."""
    return bool(value) and not (len(value) > 1 and ((value[0] == 0 and not value[1] & 0x80) or (value[0] == 0xFF and value[1] & 0x80)))


def decode_u64(value):
    """A minimal, non-negative DER INTEGER value below 2^64, as an int, or None (the verifiers' decode_u64)."""
    if not _uint_ok(value):
        return None
    v = int.from_bytes(value, "big")
    return v if v < 1 << 64 else None


def alg_id(node):
    """An AlgorithmIdentifier: a SEQUENCE of a decodable OID and at most one parameter. Returns the OID or raises
    evidence-shape."""
    if node.tag != 0x30 or not 1 <= len(node.children) <= 2 or node[0].tag != 0x06 or not _oid_decodable(node[0].value):
        raise Bad("evidence-shape", "malformed AlgorithmIdentifier")
    return oid(node[0])


def hash_alg(node):
    """A hash AlgorithmIdentifier (message imprint, SignerInfo digest algorithm, ESSCertIDv2 hash algorithm):
    an AlgorithmIdentifier whose parameters are absent or exactly NULL (05 00); otherwise evidence-shape."""
    if node.tag != 0x30 or not 1 <= len(node.children) <= 2 or (len(node.children) == 2 and encode(node[1]) != b"\x05\x00"):
        raise Bad("evidence-shape", "hash AlgorithmIdentifier parameters must be absent or NULL")
    return alg_id(node)


def parse_request(der):
    """TimeStampReq (RFC 3161 2.4.1), strictly: version 1, a messageImprint whose hash AlgorithmIdentifier has
    absent or NULL parameters, then the optional fields in their ASN.1 order, each at most once: reqPolicy (an
    OID, structure only, arcs of any size), nonce (a minimal INTEGER), certReq (DEFAULT FALSE, so only an
    explicit TRUE is DER) and non-empty extensions. Anything else is evidence-shape. The nonce is kept as its
    DER content bytes; a request without one is tsa-nonce-mismatch in check_token.
    As in the verifiers, the request is read only as deep as these checks need: the TimeStampReq's fields, the
    messageImprint's, the hash AlgorithmIdentifier's, and the extensions' list, whose entries must be SEQUENCEs;
    nothing inside an extension is read."""
    tag, start, end = _header(der, 0, len(der))
    if end != len(der):
        raise Bad("evidence-shape", "trailing bytes after DER")
    req = Node._of(tag, der, start, end)
    if req.tag != 0x30:
        raise Bad("evidence-shape", "TimeStampReq must be a SEQUENCE")
    req.children = _level(req)
    if len(req.children) < 2 or req[0].tag != 0x02 or req[0].value != b"\x01":
        raise Bad("evidence-shape", "TimeStampReq version must be 1")
    imprint = req[1]
    if imprint.tag != 0x30:
        raise Bad("evidence-shape", "malformed messageImprint in the request")
    imprint.children = _level(imprint)
    if len(imprint.children) != 2 or imprint[1].tag != 0x04:
        raise Bad("evidence-shape", "malformed messageImprint in the request")
    if imprint[0].tag == 0x30:
        imprint[0].children = _level(imprint[0])
    hash_alg(imprint[0])
    fields = {"hashAlgDer": imprint[0][0].value, "hash": imprint[1].value.hex(), "nonce": None}
    stage = 0
    for child in req.children[2:]:
        if child.tag == 0x06 and stage < 1:
            if not oid_value_ok(child.value):
                raise Bad("evidence-shape", "malformed reqPolicy")
            stage = 1
        elif child.tag == 0x02 and stage < 2:
            if not der_int_ok(child.value):
                raise Bad("evidence-shape", "non-minimal request nonce")
            fields["nonce"], stage = child.value, 2
        elif child.tag == 0x01 and stage < 3:
            if child.value != b"\xff":
                raise Bad("evidence-shape", "certReq FALSE must be omitted (DER DEFAULT)")
            stage = 3
        elif child.tag == 0xA0 and stage < 4:
            exts = _level(child)
            if not exts or any(c.tag != 0x30 for c in exts):
                raise Bad("evidence-shape", "malformed request extensions")
            stage = 4
        else:
            raise Bad("evidence-shape", "unexpected or misordered TimeStampReq field")
    return fields


def _shape(ok, what):
    if not ok:
        raise Bad("evidence-shape", what)


def _explicit0(node):
    """A [0] EXPLICIT wrapper holding exactly one element."""
    _shape(node.tag == 0xA0 and node.children is not None and len(node.children) == 1, "expected [0] holding one element")
    return node[0]


def parse_gen_time(node):
    """TSTInfo.genTime: GeneralizedTime YYYYMMDDHHMMSS[.f*]Z, a valid date, a fraction (if any) of ASCII digits
    with no trailing zero, of any length. Returns (whole seconds as an Instant, the fraction as a Fraction
    (fraction_of))."""
    _shape(node.tag == 0x18, "genTime must be a GeneralizedTime")
    try:
        text = node.value.decode("ascii")
    except UnicodeDecodeError:
        raise Bad("evidence-shape", "genTime is not ASCII") from None
    _shape(text.endswith("Z"), "genTime must end in Z")
    base, _, frac = text[:-1].partition(".")
    _shape(len(base) == 14, "genTime must have 14 digits before any fraction")
    whole = civil_time(base)
    if "." in text:
        _shape(frac != "" and frac.isascii() and frac.isdigit() and not frac.endswith("0"), "bad genTime fraction")
        return whole, fraction_of(frac)
    return whole, Fraction(0)


def _status_ok(node):
    """PKIStatusInfo: status 0 or 1, then an optional non-empty SEQUENCE of UTF8String, then an optional BIT
    STRING, and nothing else."""
    if node.tag != 0x30 or not node.children or node[0].tag != 0x02 or decode_u64(node[0].value) not in (0, 1):
        return False
    rest = node.children[1:]
    if rest and rest[0].tag == 0x30:
        if not rest[0].children or any(t.tag != 0x0C for t in rest[0].children):
            return False
        rest = rest[1:]
    if rest and rest[0].tag == 0x03:
        rest = rest[1:]
    return not rest


def _parse_tst_info(tst_der):
    _shape(strict_der_ok(tst_der), "the TSTInfo is not strict DER")
    tst = parse(tst_der)
    ch = tst.children
    _shape(tst.tag == 0x30 and len(ch) >= 5, "TSTInfo must be a SEQUENCE of at least five fields")
    _shape(ch[0].tag == 0x02 and decode_u64(ch[0].value) == 1, "TSTInfo version must be 1")
    _shape(ch[1].tag == 0x06, "TSTInfo.policy must be an OID")
    mi = ch[2]
    _shape(mi.tag == 0x30 and len(mi.children) == 2 and mi[1].tag == 0x04, "malformed messageImprint")
    imprint_alg = hash_alg(mi[0])
    _shape(ch[3].tag == 0x02 and ch[4].tag == 0x18, "TSTInfo serialNumber and genTime")
    whole, frac = parse_gen_time(ch[4])
    # TSTInfo.policy is matched by its DER bytes (design 6.2 step 7) and never written out, so it is not decoded:
    # a token may carry a policy OID of any size.
    fields = {"version": 1, "policyOid": None, "policyDer": ch[1].value, "hashAlg": imprint_alg,
              "hashAlgDer": mi[0][0].value, "hash": mi[1].value.hex(), "serial": integer(ch[3]),
              "genTimeWhole": whole, "genTimeFraction": frac,
              "genTime": whole + timedelta(seconds=1) if frac else whole,  # rounded up (N1)
              "accuracy": None, "accuracyExact": None, "nonce": None, "tstDer": tst_der}
    i = 5
    if i < len(ch) and ch[i].tag == 0x30:  # Accuracy
        acc, k = ch[i].children, 0
        secs = millis = micros = 0
        if k < len(acc) and acc[k].tag == 0x02:
            secs = decode_u64(acc[k].value)
            _shape(secs is not None, "accuracy seconds")
            k += 1
        for tag in (0x80, 0x81):
            if k < len(acc) and acc[k].tag == tag:
                v = decode_u64(acc[k].value)
                _shape(v is not None and 1 <= v <= 999, "accuracy millis or micros must be 1 to 999")
                millis, micros = (v, micros) if tag == 0x80 else (millis, v)
                k += 1
        _shape(k == len(acc), "unexpected element in accuracy")
        fields["accuracy"] = secs + (1 if millis or micros else 0)
        fields["accuracyExact"] = secs + Fraction(millis, 1000) + Fraction(micros, 1000000)
        i += 1
    if i < len(ch) and ch[i].tag == 0x01:  # ordering, DEFAULT FALSE: only an explicit TRUE is DER
        _shape(ch[i].value == b"\xff", "ordering FALSE must be omitted")
        i += 1
    if i < len(ch) and ch[i].tag == 0x02:
        fields["nonce"] = ch[i].value
        i += 1
    if i < len(ch) and ch[i].tag == 0xA0:  # tsa [0] EXPLICIT GeneralName
        _shape(_explicit0(ch[i]).tag & 0xC0 == 0x80, "tsa must hold a GeneralName")
        i += 1
    if i < len(ch) and ch[i].tag == 0xA1:  # extensions [1]
        _shape(bool(ch[i].children) and all(e.tag == 0x30 for e in ch[i].children), "malformed TSTInfo extensions")
        i += 1
    _shape(i == len(ch), "unexpected element in TSTInfo")
    return fields


def parse_response(der):
    """Design 6.2, before step 1: the response is strict DER, and the TimeStampResp, ContentInfo, SignedData and
    TSTInfo have the token structure; otherwise evidence-shape. Returns the TSTInfo fields, the raw entries of
    the certificates field and the SignerInfos SET (read later, in the order of the checks)."""
    _shape(strict_der_ok(der), "the response is not strict DER")
    resp = parse(der)
    _shape(resp.tag == 0x30 and len(resp.children) == 2, "TimeStampResp must hold status and token")
    _shape(_status_ok(resp[0]), "PKIStatusInfo must be granted (0 or 1) and well-formed")
    ci = resp[1]
    _shape(ci.tag == 0x30 and len(ci.children) == 2 and ci[0].tag == 0x06 and _oid_decodable(ci[0].value)
           and oid(ci[0]) == OID_SIGNED_DATA, "token is not a SignedData ContentInfo")
    sd = _explicit0(ci[1])
    sdc = sd.children or []
    _shape(sd.tag == 0x30 and len(sdc) >= 3, "malformed SignedData")
    _shape(sdc[0].tag == 0x02 and decode_u64(sdc[0].value) == 3, "SignedData version must be 3")
    _shape(sdc[1].tag == 0x31, "digestAlgorithms must be a SET")
    for a in sdc[1].children:
        alg_id(a)
    eci = sdc[2]
    _shape(eci.tag == 0x30 and len(eci.children) == 2 and eci[0].tag == 0x06 and _oid_decodable(eci[0].value)
           and oid(eci[0]) == OID_TSTINFO, "eContentType is not id-ct-TSTInfo")
    octets = _explicit0(eci[1])
    _shape(octets.tag == 0x04, "eContent must be an OCTET STRING")
    rest, k = sdc[3:], 0
    certs, signer_infos = [], None
    if k < len(rest) and rest[k].tag == 0xA0:
        certs = rest[k].children
        k += 1
    if k < len(rest) and rest[k].tag == 0xA1:
        k += 1
    if k < len(rest) and rest[k].tag == 0x31:
        signer_infos = rest[k]
        k += 1
    _shape(k == len(rest), "unexpected element in SignedData")
    fields = _parse_tst_info(octets.value)
    fields.update(certs=certs, signerInfos=signer_infos)
    return fields


def read_certs(fields):
    """Design 6.2 step 6: the token's certificates field holds at most 32 entries, each a well-formed certificate
    under the profile (cert_profile_ok), otherwise the token is evidence-shape; a repeated certificate is kept
    once. Replaces fields["certs"] (the raw entries) with Cert objects; idempotent."""
    nodes = fields["certs"]
    if nodes and isinstance(nodes[0], Cert):
        return nodes
    if len(nodes) > MAX_TOKEN_CERTS or not all(cert_profile_ok(n) for n in nodes):
        raise Bad("evidence-shape", "a certificates entry is not a well-formed certificate, or there are more than 32")
    certs, seen_der = [], set()
    for n in nodes:
        der_bytes = encode(n)
        if der_bytes not in seen_der:
            seen_der.add(der_bytes)
            certs.append(Cert(der_bytes))
    fields["certs"] = certs
    return certs


def read_signer_info(fields):
    """The single SignerInfo (RFC 5652 5.3) and its signed attributes, checked in the verifiers' order: no
    SignerInfo, or more than one, or no signed attributes, or a duplicate signed attribute, is
    tsa-signature-invalid; a sid that is not issuerAndSerialNumber is tsa-signing-cert-mismatch; any other
    deviation from the structure is evidence-shape. Idempotent."""
    if "sid" in fields:
        return fields
    sis = fields["signerInfos"].children if fields["signerInfos"] is not None else []
    if len(sis) != 1 or sis[0].tag != 0x30:
        raise Bad("tsa-signature-invalid", "exactly one SignerInfo is required (S2)")
    si = sis[0].children
    _shape(len(si) >= 5 and si[0].tag == 0x02, "malformed SignerInfo")
    if si[1].tag != 0x30:
        raise Bad("tsa-signing-cert-mismatch", "only issuerAndSerialNumber identifiers are supported here")
    sid = si[1].children
    _shape(len(sid) == 2 and sid[0].tag == 0x30 and sid[1].tag == 0x02, "malformed issuerAndSerialNumber")
    _shape(decode_u64(si[0].value) == 1, "SignerInfo version must be 1")
    digest_alg = hash_alg(si[2])
    k, attrs_node = 3, None
    if si[k].tag == 0xA0:
        attrs_node, k = si[k], k + 1
    _shape(k < len(si), "SignerInfo lacks signatureAlgorithm")
    sig_alg = alg_id(si[k])
    k += 1
    _shape(k < len(si) and si[k].tag == 0x04, "SignerInfo signature must be an OCTET STRING")
    signature = si[k].value
    k += 1
    if k < len(si) and si[k].tag == 0xA1:
        k += 1
    _shape(k == len(si), "unexpected element in SignerInfo")
    if attrs_node is None:
        raise Bad("tsa-signature-invalid", "signed attributes are required")
    seen, digest, content_type, ess_v1, ess_v2 = set(), None, None, None, None
    for a in attrs_node.children:
        _shape(a.tag == 0x30 and len(a.children) == 2 and a[0].tag == 0x06 and a[1].tag == 0x31
               and _oid_decodable(a[0].value), "malformed signed attribute")
        name = oid(a[0])
        if name in seen:
            raise Bad("tsa-signature-invalid", "duplicate signed attribute")
        seen.add(name)
        _shape(len(a[1].children) == 1, "a signed attribute must hold one value")
        value = a[1][0]
        if name == OID_MESSAGE_DIGEST:
            _shape(value.tag == 0x04, "messageDigest must be an OCTET STRING")
            digest = value.value
        elif name == OID_CONTENT_TYPE:
            _shape(value.tag == 0x06 and _oid_decodable(value.value), "contentType must be an OID")
            content_type = oid(value)
        elif name == OID_SIGNING_CERT:
            ess_v1 = value
        elif name == OID_SIGNING_CERT_V2:
            ess_v2 = value
    fields.update(sid=(encode(sid[0]), integer(sid[1])), sidSerialDer=sid[1].value, digestAlg=digest_alg, sigAlg=sig_alg,
                  signature=signature, signedAttrsDer=encode(Node(0x31, children=attrs_node.children)),
                  messageDigest=digest, contentType=content_type, essV1=ess_v1, essV2=ess_v2)
    return fields


def _first_ess_cert_id(node):
    """The fields of the first ESSCertID(v2) of a SigningCertificate(V2) value, or None: the value is a SEQUENCE
    of `certs` and at most one more SEQUENCE; `certs` is a non-empty SEQUENCE of SEQUENCEs."""
    if node.tag != 0x30 or not 1 <= len(node.children) <= 2 or any(c.tag != 0x30 for c in node.children):
        return None
    ids = node[0].children
    if not ids or any(c.tag != 0x30 for c in ids):
        return None
    return ids[0].children


def ess_binds(fields, cert):
    """Whether the signed SigningCertificate attribute binds `cert` (design 6.2 step 3): the first ESSCertIDv2
    if a SigningCertificateV2 attribute is present, else the first ESSCertID. ESSCertIDv2 is an optional hash
    AlgorithmIdentifier (SHA-256 when absent; SHA-256, SHA-384 or SHA-512), the hash, an optional IssuerSerial
    (ignored) and nothing else; ESSCertID is the SHA-1 hash and an optional IssuerSerial. Anything else binds
    nothing."""
    if fields["essV2"] is not None:
        f = _first_ess_cert_id(fields["essV2"])
        if f is None or not f:
            return False
        i, alg = 0, SHA256_OID
        if f[0].tag == 0x30:
            try:
                alg = hash_alg(f[0])
            except Bad:
                return False
            i = 1
        if i >= len(f) or f[i].tag != 0x04:
            return False
        h = f[i].value
        i += 1
        if i < len(f) and f[i].tag == 0x30:
            i += 1
        if i != len(f) or alg not in (SHA256_OID, "2.16.840.1.101.3.4.2.2", "2.16.840.1.101.3.4.2.3"):
            return False
        return HASHES[alg](cert.der).digest() == h
    if fields["essV1"] is not None:
        f = _first_ess_cert_id(fields["essV1"])
        if not f or f[0].tag != 0x04 or len(f) > 2 or (len(f) == 2 and f[1].tag != 0x30):
            return False
        return hashlib.sha1(cert.der).digest() == f[0].value
    return False


def check_token(fields, target_sha256, request_der):
    """Design 6.2 steps 1-5 on a parsed token, in the verifiers' order. Returns the signer certificate. Raises Bad.
    The request, when the evidence carries one, is parsed after the imprint check (steps 1-2)."""
    if fields["hashAlg"] != SHA256_OID or fields["hash"] != target_sha256:
        raise Bad("tsa-imprint-mismatch", "messageImprint does not equal the target digest")
    if request_der is not None:
        request = parse_request(request_der)
        if request["nonce"] is None:
            raise Bad("tsa-nonce-mismatch", "the request carries no nonce")
        if request["nonce"] != fields["nonce"] or request["hashAlgDer"] != fields["hashAlgDer"] or request["hash"] != fields["hash"]:
            raise Bad("tsa-nonce-mismatch", "token nonce or imprint differs from the request")
    read_certs(fields)  # design 6.2 step 6, after steps 1-2 as in the verifiers
    read_signer_info(fields)
    # Step 3: the signer is the first certificate (repeats kept once) whose issuer and serial number are those
    # the SignerInfo names and whose hash the signed SigningCertificate attribute binds.
    issuer, serial = fields["sid"][0], fields["sidSerialDer"]
    signer = next((c for c in fields["certs"] if c.issuer_der == issuer and c.serial_der == serial and ess_binds(fields, c)), None)
    if signer is None:
        raise Bad("tsa-signing-cert-mismatch", "no certificate with the SignerInfo's issuer and serial is bound by the ESSCertID")
    if not eku_is_timestamping_only_and_critical(signer):
        raise Bad("tsa-eku-invalid", "signer certificate EKU is not exactly id-kp-timeStamping, critical")
    if signer.n is None or fields["digestAlg"] != SHA256_OID or fields["sigAlg"] not in RSA_OIDS:
        raise Bad("unsupported-algorithm", "unsupported digest or signature algorithm (design 6.2, D7)")
    if fields["contentType"] != OID_TSTINFO:
        raise Bad("tsa-signature-invalid", "contentType attribute is missing or not id-ct-TSTInfo")
    if fields["messageDigest"] != hashlib.sha256(fields["tstDer"]).digest():
        raise Bad("tsa-signature-invalid", "messageDigest is missing or does not match TSTInfo")
    if not rsa_verify(signer.n, signer.e, fields["signedAttrsDer"], fields["signature"]):
        raise Bad("tsa-signature-invalid", "CMS signature does not verify")
    return signer


MAX_PATH_CERTS = 10  # as the verifiers' MAX_PATH_CERTS: a path is extended only while it has at most 10 certificates
SHA256_WITH_RSA = "1.2.840.113549.1.1.11"


def validate_path(signer, certs, root, at, revoked=None):
    """RFC 5280 path validation at genTime (design 6.2 step 6), the search the Rust and Go verifiers make
    (build_valid_path). Returns the path from the signer to the pinned root, or raises Bad("unsupported-algorithm")
    or Bad("path-invalid").

    A path is valid when every link is supported (sha256WithRSAEncryption under a usable RSA key, D7), every
    signature verifies, the signer has no unknown critical extension, is valid at `at` and, if it has keyUsage,
    asserts digitalSignature or nonRepudiation, every issuer (the root included) has no unknown critical extension,
    is valid at `at`, has basicConstraints cA and, if it has keyUsage, keyCertSign, and has no more
    non-self-issued intermediates below it than its pathLenConstraint, and at most 11 certificates are below the
    root, the TSA certificate and up to 10 intermediates (a path is extended only while it has at most
    MAX_PATH_CERTS certificates, and the root link is checked from one more). `revoked(cert)` is step 9 for one certificate.

    The result, in order: a valid path with no revoked certificate; else a valid path with one (step 9 then
    decides); else `unsupported-algorithm` if a certificate reached over valid links names as its issuer a
    certificate whose key or signature algorithm is unsupported; else `path-invalid`. So neither the order of
    the unsigned certificates field nor an added well-formed certificate changes the outcome of a valid token.

    The search is breadth-first over (certificate, non-self-issued intermediates below it, certificates so far),
    skipping a state when the same certificate was already reached with no more of either: every check is
    monotone in both, so the skipped state reaches nothing the kept one cannot. Each (child, issuer) signature
    is checked at most once, so at most 32 x 33 checks are made."""
    floor, ceil = at if isinstance(at, tuple) else (at, at)
    revoked = revoked or (lambda cert: False)
    pool = list(certs)
    if not any(c is signer for c in pool):
        raise Bad("path-invalid", "the signer is not in the certificates field")
    within = lambda c: c.not_before <= floor and ceil <= c.not_after

    def leaf_ok(c):
        ku = c.key_usage()
        return not c.unknown_critical() and within(c) and (ku is None or bool(ku & {0, 1}))

    def ca_ok(c, below):
        if c.unknown_critical() or not within(c):
            return False
        ca, path_len = c.basic_constraints()
        ku = c.key_usage()
        return ca and (path_len is None or below <= path_len) and (ku is None or 5 in ku)

    def supported(child, issuer):
        return child.sig_alg == SHA256_WITH_RSA and issuer.n is not None

    signed = {}

    def verify(child, issuer):
        key = (id(child), id(issuer))
        if key not in signed:
            signed[key] = cert_signed_by(child, issuer)  # names match and the link is supported, so it does not raise
        return signed[key]

    signer_ok = leaf_ok(signer)
    is_revoked = {id(c): revoked(c) for c in pool + [root]}

    # Pruning, which changes no outcome: a certificate is entered only if, ignoring every check but names and
    # signatures, it can lead to the root or to a link that cannot be checked. A branch that can do neither can
    # complete no path and see no unsupported link. Both are computed backwards, checking signatures only with
    # keys of certificates already shown to lead there, so certificates that sign one another without leading
    # anywhere cost no signature check.
    def can_check(child, issuer):
        return supported(child, issuer) and verify(child, issuer)

    to_root = {id(c) for c in pool if c.issuer_der == root.subject_der and can_check(c, root)}
    frontier = [c for c in pool if id(c) in to_root]
    while frontier:
        nxt = []
        for y in frontier:
            for x in pool:
                if id(x) not in to_root and x is not y and x.issuer_der == y.subject_der and can_check(x, y):
                    to_root.add(id(x))
                    nxt.append(x)
        frontier = nxt
    # Reaching a link that cannot be checked: backwards from the certificates that have one, over links whose
    # signature verifies, at most MAX_PATH_CERTS links back (no state further out could see one).
    to_unsupported = {id(x) for x in pool if (x.issuer_der == root.subject_der and not supported(x, root))
                      or any(y is not x and y.subject_der == x.issuer_der and not supported(x, y) for y in pool)}
    frontier = [c for c in pool if id(c) in to_unsupported]
    for _ in range(MAX_PATH_CERTS):
        nxt = []
        for y in frontier:
            for x in pool:
                if id(x) not in to_unsupported and x is not y and x.issuer_der == y.subject_der and can_check(x, y):
                    to_unsupported.add(id(x))
                    nxt.append(x)
        frontier = nxt

    def unsupported_from(c, length):
        """Whether processing a state of `c` at this path length reaches a link that cannot be checked."""
        if c.issuer_der == root.subject_der and not supported(c, root):
            return True
        return length <= MAX_PATH_CERTS and any(y is not c and y.subject_der == c.issuer_der and not supported(c, y) for y in pool)

    def search(allow_revoked, enter, find_unsupported):
        """The verifiers' breadth-first search for one pass, entering only certificates in `enter`. Looking for a
        path, it returns the first path found or None. Looking for an unsupported link (once no path exists), it
        returns True as soon as a state is reached whose processing would see one, else False."""
        allowed = lambda c: allow_revoked or not is_revoked[id(c)]
        states, reached = [], {}
        if allowed(signer):
            states.append((signer, 0, 1, None))
            reached[id(signer)] = [(0, 1)]
            if find_unsupported and unsupported_from(signer, 1):
                return True
        q = 0
        while q < len(states):
            x, below, length, _ = states[q]
            if not find_unsupported and x.issuer_der == root.subject_der and supported(x, root) \
                    and signer_ok and allowed(root) and ca_ok(root, below) and verify(x, root):
                path, s = [root], q
                while s is not None:
                    path.append(states[s][0])
                    s = states[s][3]
                return path[::-1]
            if length > MAX_PATH_CERTS:
                q += 1
                continue
            for y in pool:
                if y is x or y.subject_der != x.issuer_der or not supported(x, y):
                    continue
                if id(y) not in enter or not allowed(y) or not ca_ok(y, below) or not verify(x, y):
                    continue
                nxt = (below + (y.issuer_der != y.subject_der), length + 1)
                seen = reached.setdefault(id(y), [])
                if any(b <= nxt[0] and n <= nxt[1] for b, n in seen):
                    continue
                seen.append(nxt)
                states.append((y, nxt[0], nxt[1], q))
                if find_unsupported and unsupported_from(y, nxt[1]):
                    return True
            q += 1
        return False if find_unsupported else None

    # Every certificate on a valid path can lead to the root, so a path is looked for among those alone: the states
    # of those certificates, and their order, are those of the full search, so the same path is found first.
    any_revoked = any(is_revoked.values())
    found = search(False, to_root, False)
    if found is None and any_revoked:
        found = search(True, to_root, False)
    if found is not None:
        return found
    # No valid path: the outcome is `unsupported` if the last pass would have reached an unsupported link.
    if search(any_revoked, to_root | to_unsupported, True):
        raise Bad("unsupported-algorithm", "a certificate on every way to the root has an unsupported key or signature algorithm")
    raise Bad("path-invalid", "no valid path to the pinned root")


def chain_to_root(signer, certs, root, at=None):
    """Kept for the wrong-implementation self-test: signatures only, which is NOT path validation (D4)."""
    current, seen = signer, 0
    while seen < 4:
        if cert_signed_by(current, root):
            return True
        nxt = next((c for c in certs if c.subject_der == current.issuer_der and c is not current), None)
        if nxt is None or not cert_signed_by(current, nxt):
            return False
        current, seen = nxt, seen + 1
    return False


# ------------------------------------------------------------------ OpenTimestamps (python-opentimestamps at 8c3dc6fb)

OTS_MAGIC = b"\x00OpenTimestamps\x00\x00Proof\x00\xbf\x89\xe2\xe8\x84\xe8\x92\x94"
OTS_BITCOIN = bytes.fromhex("0588960d73d71901")
OTS_PENDING = bytes.fromhex("83dfe30d2ef90c8e")


class _Reader:
    def __init__(self, data):
        self.data, self.pos = data, 0

    def take(self, n):
        if self.pos + n > len(self.data):
            raise Bad("evidence-shape", "truncated OpenTimestamps proof")
        b = self.data[self.pos:self.pos + n]
        self.pos += n
        return b

    def varuint(self):
        """An unsigned LEB128 integer of at most nine bytes (below 2^63), as the verifiers read it."""
        value, shift = 0, 0
        while True:
            b = self.take(1)[0]
            value |= (b & 0x7F) << shift
            if not b & 0x80:
                return value
            shift += 7
            if shift >= 63:
                raise Bad("evidence-shape", "varuint longer than nine bytes")

    def varbytes(self):
        return self.take(self.varuint())


# Safety limits on a proof (design 6.2, OpenTimestamps limits), as the Rust and Go verifiers enforce them.
OTS_MAX_PROOF_BYTES = 1 << 20   # the whole proof, magic included
OTS_MAX_PATH_OPS = 256          # operations on any path from the file digest to an attestation; forks do not count
OTS_MAX_MSG_BYTES = 4096        # the longest message an operation may produce
OTS_MAX_STEPS = 4096            # operations plus attestations in the whole proof; forks do not count


def ots_parse(data, expected_digest=None):
    """Returns (file digest, list of (attestation kind, payload, commitment)). Linear and forked proofs.
    With `expected_digest`, a file digest that differs is evidence-wrong-target before the operations are read.
    Supported operations are exactly append (0xf0), prepend (0xf1) and SHA-256 (0x08); a fork branch may not
    begin with another fork; a Bitcoin attestation's payload is exactly one varuint; nothing may follow."""
    if len(data) > OTS_MAX_PROOF_BYTES:
        raise Bad("evidence-shape", "proof larger than 1 MiB")
    r = _Reader(data)
    if r.take(len(OTS_MAGIC)) != OTS_MAGIC or r.varuint() != 1:  # the version, a varuint, in any of its encodings
        raise Bad("evidence-shape", "not an OpenTimestamps proof, version 1")
    if r.take(1) != b"\x08":
        raise Bad("evidence-shape", "file hash op must be sha256")
    digest = r.take(32)
    if expected_digest is not None and digest != expected_digest:
        raise Bad("evidence-wrong-target", "the proof's file digest is not the target")
    out = []
    steps = [0]

    def walk(msg, depth):
        if depth > OTS_MAX_PATH_OPS:
            raise Bad("evidence-shape", "proof too deep")
        while True:
            tag = r.take(1)
            if tag == b"\xff":
                walk_one(msg, r.take(1), depth + 1)
                continue
            walk_one(msg, tag, depth + 1)
            return

    def walk_one(msg, tag, depth):
        steps[0] += 1
        if tag != b"\xff" and steps[0] > OTS_MAX_STEPS:
            raise Bad("evidence-shape", "more than 4,096 operations and attestations")
        if tag == b"\x00":
            kind = r.take(8)
            payload = r.varbytes()
            if kind == OTS_BITCOIN:
                p = _Reader(payload)
                p.varuint()
                if p.pos != len(payload):
                    raise Bad("evidence-shape", "trailing bytes in a Bitcoin attestation payload")
            out.append((kind, payload, msg))
            return
        if tag in (b"\xf0", b"\xf1"):
            arg = r.varbytes()
            if len(msg) + len(arg) > OTS_MAX_MSG_BYTES:
                raise Bad("evidence-shape", "operation result longer than 4,096 bytes")
            msg = msg + arg if tag == b"\xf0" else arg + msg
        elif tag == b"\x08":
            msg = hashlib.sha256(msg).digest()
        else:
            raise Bad("evidence-shape", f"unsupported op 0x{tag.hex()}")
        walk(msg, depth)

    walk(digest, 0)
    if r.pos != len(data):
        raise Bad("evidence-shape", "trailing bytes after proof")
    return digest, out


def headers_from_file(data):
    if len(data) % 80:
        raise Bad("evidence-shape", "header file length is not a multiple of 80")
    return [data[i:i + 80] for i in range(0, len(data), 80)]


def compact_target(bits):
    """The target encoded by a header's compact nBits, or None when it is invalid: the sign bit (0x00800000) is
    set, or the exponent is above 32 so the target would not fit in 256 bits. Exponents below 3 shift the
    mantissa right. This is how the Rust and Go verifiers decode it."""
    exponent, mantissa = bits >> 24, bits & 0xFFFFFF
    if mantissa & 0x800000 or exponent > 32:
        return None
    return mantissa >> (8 * (3 - exponent)) if exponent <= 3 else mantissa << (8 * (exponent - 3))


def header_ok_at(chain, h):
    """Header h has enough proof of work for its own nBits and, above the first, links to header h - 1."""
    hdr = chain[h]
    target = compact_target(int.from_bytes(hdr[72:76], "little"))
    if target is None or int.from_bytes(hashlib.sha256(hashlib.sha256(hdr).digest()).digest(), "little") > target:
        return False
    return not h or hdr[4:36] == hashlib.sha256(hashlib.sha256(chain[h - 1]).digest()).digest()


def header_ok(chain, height):
    """Proof of work and linkage from the pinned first header to `height`."""
    return all(header_ok_at(chain, h) for h in range(height + 1))


def header_hash(hdr):
    return hashlib.sha256(hashlib.sha256(hdr).digest()).digest()


def linked_to_checkpoint(chain, height, checkpoint_height, checkpoint_sha256):
    """D3: the attested header must be an ancestor of a pinned checkpoint header. The checkpoint is the
    SHA-256 of the raw 80-byte header at `checkpoint_height`, taken from the verifier's own node. A fork cannot
    contain the checkpoint without reproducing every header back to the attested one."""
    if height > checkpoint_height or checkpoint_height >= len(chain) \
            or hashlib.sha256(chain[checkpoint_height]).hexdigest() != checkpoint_sha256:
        return False
    for h in range(checkpoint_height, height, -1):
        if chain[h][4:36] != header_hash(chain[h - 1]):
            return False
    return True


def header_time(hdr):
    return Instant(int.from_bytes(hdr[68:72], "little"))
