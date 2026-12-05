"""Tiny sample app used by `edge-oracle --code examples/code` (never executed)."""

from enum import Enum


class CouponStatus(Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    EXPIRED = "expired"
    ARCHIVED = "archived"


class Role(Enum):
    OWNER = "owner"
    STORE_ADMIN = "store_admin"
    SUPPORT_AGENT = "support_agent"
    SHOPPER = "shopper"


class Coupon:
    code = CharField(max_length=16)  # noqa: F821 - illustrative Django-style field
    discount_percentage = DecimalField(min_value=1, max_value=90)  # noqa: F821
    max_redemptions = IntegerField(min_value=1)  # noqa: F821
