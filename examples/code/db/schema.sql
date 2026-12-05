-- Tiny sample schema used by `edge-oracle --code examples/code` (never executed).
CREATE TABLE coupons (
  id          BIGSERIAL PRIMARY KEY,
  code        VARCHAR(16) NOT NULL UNIQUE,
  status      TEXT NOT NULL CHECK (status IN ('draft', 'active', 'paused', 'expired', 'archived')),
  expires_at  TIMESTAMPTZ
);
