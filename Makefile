.PHONY: test lint format examples demo

test:
	python -m pytest -q

lint:
	ruff check .
	ruff format --check .

format:
	ruff format .

demo:
	PYTHONPATH=src python -m edge_oracle --demo

# Regenerate the committed example outputs (deterministic: re-running gives identical files).
examples:
	PYTHONPATH=src python -m edge_oracle examples/stories/checkout-coupon.md --feature examples/features/checkout-coupon.feature -q --out examples/output/checkout-coupon
	PYTHONPATH=src python -m edge_oracle examples/stories/checkout-coupon.md --feature examples/features/checkout-coupon.feature --code examples/code -q --out examples/output/checkout-coupon-with-code
	PYTHONPATH=src python -m edge_oracle examples/stories/invite-teammate.md -q --out examples/output/invite-teammate
	PYTHONPATH=src python -m edge_oracle examples/stories/csv-import.md -q --out examples/output/csv-import
	PYTHONPATH=src python -m edge_oracle examples/stories/jira-export.csv -q --out examples/output/jira-export
