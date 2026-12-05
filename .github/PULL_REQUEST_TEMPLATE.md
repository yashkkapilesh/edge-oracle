## What does this change?

## Checklist

- [ ] `python -m pytest -q` passes
- [ ] `ruff check . && ruff format --check .` pass
- [ ] If packs or rendering changed: `make examples` re-run and outputs committed
- [ ] No new runtime dependencies (stdlib only)
- [ ] No network calls outside `--llm`
- [ ] CHANGELOG.md updated (Unreleased)
