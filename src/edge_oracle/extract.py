"""Deterministic story understanding: actors, verbs, objects, data fields, states.

Everything here is plain regex and lexicons so the same story always yields the
same model. No network, no LLM.
"""

from __future__ import annotations

import re

from edge_oracle.models import DataField, Story, StoryModel

# (phrase, field type). Longer phrases win over shorter ones that overlap.
FIELD_LEXICON: list[tuple[str, str]] = [
    ("email address", "email"),
    ("e-mail", "email"),
    ("email", "email"),
    ("phone number", "phone"),
    ("mobile number", "phone"),
    ("telephone", "phone"),
    ("phone", "phone"),
    ("first name", "name"),
    ("last name", "name"),
    ("full name", "name"),
    ("display name", "name"),
    ("company name", "name"),
    ("team name", "name"),
    ("workspace name", "name"),
    ("product name", "name"),
    ("name", "name"),
    ("password", "password"),
    ("passcode", "password"),
    ("shipping address", "address"),
    ("billing address", "address"),
    ("postal code", "address"),
    ("postcode", "address"),
    ("zip code", "address"),
    ("address", "address"),
    ("country", "country"),
    ("coupon code", "id"),
    ("promo code", "id"),
    ("discount code", "id"),
    ("voucher code", "id"),
    ("voucher", "id"),
    ("order number", "id"),
    ("order id", "id"),
    ("sku", "id"),
    ("invite link", "url"),
    ("invitation link", "url"),
    ("url", "url"),
    ("website", "url"),
    ("unit price", "money"),
    ("price", "money"),
    ("subtotal", "money"),
    ("order total", "money"),
    ("total", "money"),
    ("amount", "money"),
    ("cost", "money"),
    ("fee", "money"),
    ("balance", "money"),
    ("discount percentage", "percentage"),
    ("percentage", "percentage"),
    ("percent", "percentage"),
    ("tax rate", "percentage"),
    ("quantity", "quantity"),
    ("number of seats", "quantity"),
    ("age", "number"),
    ("start date", "date"),
    ("end date", "date"),
    ("due date", "date"),
    ("expiry date", "date"),
    ("expiration date", "date"),
    ("expiry", "date"),
    ("deadline", "date"),
    ("date of birth", "date"),
    ("birthday", "date"),
    ("time zone", "date"),
    ("timezone", "date"),
    ("date", "date"),
    ("csv file", "file"),
    ("spreadsheet", "file"),
    ("attachment", "file"),
    ("profile photo", "file"),
    ("avatar", "file"),
    ("image", "file"),
    ("photo", "file"),
    ("file", "file"),
    ("description", "free_text"),
    ("comment", "free_text"),
    ("message", "free_text"),
    ("note", "free_text"),
    ("bio", "free_text"),
    ("reason", "free_text"),
    ("role", "list"),
    ("category", "list"),
    ("tags", "list"),
    ("checkbox", "boolean"),
    ("toggle", "boolean"),
    ("opt-in", "boolean"),
    ("opt in", "boolean"),
    ("consent", "boolean"),
]

ROLE_LEXICON: list[str] = [
    "super admin",
    "billing admin",
    "workspace admin",
    "admin",
    "administrator",
    "owner",
    "member",
    "viewer",
    "editor",
    "guest",
    "manager",
    "approver",
    "reviewer",
    "moderator",
    "contributor",
    "support agent",
    "customer",
    "shopper",
    "buyer",
    "seller",
    "merchant",
    "teammate",
]

ROLE_ALIASES: dict[str, str] = {"administrator": "admin"}

STATE_LEXICON: list[str] = [
    "draft",
    "pending",
    "active",
    "inactive",
    "archived",
    "deleted",
    "expired",
    "cancelled",
    "canceled",
    "suspended",
    "published",
    "unpublished",
    "locked",
    "completed",
    "processing",
    "paid",
    "unpaid",
    "refunded",
    "invited",
    "revoked",
    "disabled",
    "closed",
    "on hold",
    "approved",
    "rejected",
    "scheduled",
    "failed",
    "overdue",
    "redeemed",
    "shipped",
    "trial",
]

STATE_ALIASES: dict[str, str] = {"canceled": "cancelled"}

# States that are the "happy" default; acting in them is not an edge case.
HAPPY_STATES: set[str] = {"active", "published", "approved"}

VERB_LEXICON: list[str] = [
    "check out",
    "sign up",
    "log in",
    "apply",
    "checkout",
    "pay",
    "purchase",
    "buy",
    "order",
    "invite",
    "import",
    "export",
    "upload",
    "download",
    "create",
    "add",
    "edit",
    "update",
    "change",
    "delete",
    "remove",
    "archive",
    "restore",
    "cancel",
    "refund",
    "approve",
    "reject",
    "submit",
    "send",
    "share",
    "assign",
    "schedule",
    "book",
    "register",
    "reset",
    "search",
    "filter",
    "publish",
    "subscribe",
    "transfer",
    "redeem",
    "enter",
    "select",
    "save",
    "connect",
    "sync",
    "review",
    "join",
    "accept",
    "revoke",
    "map",
    "preview",
    "confirm",
]

ARTICLES = {"a", "an", "the", "my", "our", "their", "his", "her", "its", "new", "existing", "some", "all", "any", "one", "this", "that"}
STOP_WORDS = {
    "to",
    "at",
    "in",
    "on",
    "for",
    "with",
    "from",
    "so",
    "that",
    "and",
    "or",
    "by",
    "into",
    "of",
    "when",
    "while",
    "if",
    "as",
    "via",
    "using",
    "before",
    "after",
    "then",
    "is",
    "are",
    "be",
    "can",
    "i",
    "we",
    "they",
    "it",
    "them",
    "who",
    "which",
    "without",
    "per",
    "than",
}

# "confirmation email" is a notification, not a data field.
NON_FIELD_PREFIXES = re.compile(r"(?:confirmation|invitation|invite|notification|welcome|marketing|reminder|receipt|summary|verification)\s+$")
NON_FIELD_SUFFIXES = re.compile(r"^\s*(?:notification|notifications|campaign|template)s?\b")
COMPUTED_FIELDS = {"total", "order total", "subtotal", "balance"}

_WORD = re.compile(r"[a-z][a-z\-']*")


def _verb_pattern(verb: str) -> re.Pattern[str]:
    if " " in verb:
        head, tail = verb.split(" ", 1)
        return re.compile(rf"\b{head}(?:s|ed|ing)?\s+{tail}\b")
    forms = {verb, verb + "s", verb + "es", verb + "ed", verb + "ing"}
    if verb.endswith("e"):
        forms |= {verb + "d", verb[:-1] + "ing"}
    if verb.endswith("y"):
        forms |= {verb[:-1] + "ies", verb[:-1] + "ied"}
    if re.search(r"[^aeiou][aeiou][bdgmnpt]$", verb):
        forms |= {verb + verb[-1] + "ed", verb + verb[-1] + "ing"}
    alt = "|".join(sorted((re.escape(f) for f in forms), key=len, reverse=True))
    return re.compile(rf"\b(?:{alt})\b")


_VERB_PATTERNS = [(v, _verb_pattern(v)) for v in VERB_LEXICON]


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def _plural_pattern(phrase: str) -> re.Pattern[str]:
    return re.compile(rf"(?<![a-z\-]){re.escape(phrase)}(?:s|es)?(?![a-z])")


def extract_actors(text: str) -> list[str]:
    """Actors from 'As a <actor>, I want ...' clauses."""
    actors: list[str] = []
    for m in re.finditer(r"\bas an?\s+([a-z][a-z \-]{1,40}?)\s*(?:,|\bi\b|\bwe\b|\bwho\b)", normalize(text)):
        words = [w for w in m.group(1).split() if w not in ARTICLES]
        actor = " ".join(words[-3:]).strip()
        actor = ROLE_ALIASES.get(actor, actor)
        if actor and actor not in actors:
            actors.append(actor)
    return actors


def extract_roles(text: str, actors: list[str]) -> list[str]:
    low = normalize(text)
    roles: list[str] = list(actors)
    consumed: list[tuple[int, int]] = []
    for role in ROLE_LEXICON:
        for m in _plural_pattern(role).finditer(low):
            if any(s <= m.start() < e for s, e in consumed):
                continue
            consumed.append((m.start(), m.end()))
            name = ROLE_ALIASES.get(role, role)
            if name not in roles and not any(name in r.split() for r in roles if " " in r):
                roles.append(name)
    return roles


def extract_states(text: str) -> list[str]:
    low = normalize(text)
    found: list[tuple[int, str]] = []
    for state in STATE_LEXICON:
        m = re.search(rf"\b{re.escape(state)}\b", low)
        if m:
            name = STATE_ALIASES.get(state, state)
            if name not in [s for _, s in found]:
                found.append((m.start(), name))
    return [s for _, s in sorted(found)]


def extract_verbs(text: str) -> list[str]:
    low = normalize(text)
    hits: list[tuple[int, str]] = []
    for verb, pat in _VERB_PATTERNS:
        m = pat.search(low)
        if m:
            hits.append((m.start(), verb))
    return [v for _, v in sorted(hits)]


def _object_after(low: str, end: int) -> str:
    words = _WORD.findall(low[end : end + 80])
    out: list[str] = []
    for w in words:
        if not out and w in ARTICLES:
            continue
        if w in STOP_WORDS or w in ARTICLES:
            break
        out.append(w)
        if len(out) == 3:
            break
    return " ".join(out)


def extract_primary_action(text: str) -> tuple[str, str]:
    """Main verb and object from the 'I want to ...' clause (or first verb found)."""
    low = normalize(text)
    m = re.search(r"\b(?:i|we)\s+(?:want|need|would like|wish)\s+(?:to\s+)?|\b(?:i|we)\s+can\s+", low)
    segment_start = m.end() if m else 0
    best: tuple[int, str, int] | None = None
    for verb, pat in _VERB_PATTERNS:
        vm = pat.search(low, segment_start)
        if vm and (best is None or vm.start() < best[0]):
            best = (vm.start(), verb, vm.end())
    if best is None:
        return "complete", "item"
    verb = best[1]
    obj = _object_after(low, best[2]) or "item"
    if verb in {"check out", "checkout"} and obj == "item":
        obj = "order"
    return verb, obj


def extract_objects(text: str) -> list[str]:
    low = normalize(text)
    objs: list[str] = []
    for _verb, pat in _VERB_PATTERNS:
        for vm in pat.finditer(low):
            obj = _object_after(low, vm.end())
            if obj and obj not in objs:
                objs.append(obj)
    return objs[:8]


_SENTENCE_SPLIT = re.compile(r"(?<=[.!?\n])\s+")
_LEN_RE = re.compile(r"(\d[\d,]*)\s*(?:characters|chars|character)\b")
_SIZE_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(kb|mb|gb)\b")
_ITEMS_RE = re.compile(
    r"(?:up to|max(?:imum)?(?: of)?|at most|no more than|limit(?:ed)? to)\s+(\d[\d,]*)\s+"
    r"(rows|items|seats|members|users|files|teammates|invites|coupons|lines|products)"
)
_RANGE_RE = re.compile(r"between\s+(\d[\d,.]*)\s+and\s+(\d[\d,.]*)")


def _num(s: str) -> float:
    return float(s.replace(",", ""))


def extract_fields(text: str) -> list[DataField]:
    """Data fields with inferred types plus any limits stated in the same sentence."""
    low = text.lower()
    hits: list[tuple[int, int, str, str]] = []
    consumed: list[tuple[int, int]] = []
    for phrase, ftype in sorted(FIELD_LEXICON, key=lambda p: -len(p[0])):
        for m in _plural_pattern(phrase).finditer(low):
            if any(s < m.end() and m.start() < e for s, e in consumed):
                continue
            consumed.append((m.start(), m.end()))
            if ftype == "email" and (NON_FIELD_PREFIXES.search(low[max(0, m.start() - 20) : m.start()]) or NON_FIELD_SUFFIXES.match(low[m.end() : m.end() + 20])):
                continue
            hits.append((m.start(), m.end(), phrase, ftype))
    hits.sort()
    fields: list[DataField] = []
    for _start, _end, phrase, ftype in hits:
        existing = next((f for f in fields if f.type == ftype and (phrase in f.name or f.name in phrase)), None)
        if existing:
            if len(phrase) > len(existing.name):
                existing.name = phrase
            continue
        fields.append(DataField(name=phrase, type=ftype, computed=phrase in COMPUTED_FIELDS))
    # Attach limits mentioned in the same sentence as the field.
    for sentence in _SENTENCE_SPLIT.split(low):
        sent_fields = [f for f in fields if re.search(rf"\b{re.escape(f.name)}", sentence)]
        if not sent_fields:
            continue
        target = sent_fields[0]
        if m := _LEN_RE.search(sentence):
            text_field = next((f for f in sent_fields if f.type not in {"file", "money", "quantity"}), target)
            text_field.limits.setdefault("max_length", _num(m.group(1)))
            text_field.evidence.append(f"story: '{m.group(0)}'")
        if m := _SIZE_RE.search(sentence):
            file_field = next((f for f in sent_fields if f.type == "file"), None)
            if file_field:
                factor = {"kb": 1 / 1024, "mb": 1.0, "gb": 1024.0}[m.group(2)]
                file_field.limits.setdefault("max_size_mb", _num(m.group(1)) * factor)
                file_field.evidence.append(f"story: '{m.group(0)}'")
        if m := _RANGE_RE.search(sentence):
            num_field = next((f for f in sent_fields if f.type in {"quantity", "number", "percentage", "money"}), None)
            if num_field:
                num_field.limits.setdefault("min_value", _num(m.group(1)))
                num_field.limits.setdefault("max_value", _num(m.group(2)))
                num_field.evidence.append(f"story: '{m.group(0)}'")
    return fields[:14]


def extract_story_limits(text: str) -> tuple[dict[str, float], str]:
    """Story-level item limits such as 'up to 10,000 rows' -> ({'max_items': 10000}, 'rows')."""
    low = text.lower()
    limits: dict[str, float] = {}
    unit = ""
    if m := _ITEMS_RE.search(low):
        limits["max_items"] = _num(m.group(1))
        unit = m.group(2)
    return limits, unit


def extract(story: Story) -> StoryModel:
    """Build the deterministic StoryModel for one story."""
    text = story.text
    actors = extract_actors(text)
    roles = extract_roles(text, actors)
    if not actors:
        actors = [roles[0]] if roles else ["user"]
        if not roles:
            roles = ["user"]
    action, obj = extract_primary_action(text)
    fields = extract_fields(text)
    limits, unit = extract_story_limits(text)
    if "max_items" in limits:
        for f in fields:
            by_unit = unit and (unit.rstrip("s") in f.name)
            if by_unit or (f.type == "file" and unit in {"rows", "lines", "items", "products"}):
                f.limits.setdefault("max_items", limits["max_items"])
    return StoryModel(
        title=story.title or "Untitled story",
        text=text,
        key=story.key,
        actors=actors,
        roles=roles,
        verbs=extract_verbs(text),
        objects=extract_objects(text),
        action=action,
        object=obj,
        fields=fields,
        states=extract_states(text),
    )
