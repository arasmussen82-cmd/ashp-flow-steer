#!/bin/bash
set -e

echo "=== black ==="
black custom_components/ashp_flow_steer/

echo "=== ruff format ==="
ruff format custom_components/ashp_flow_steer/ tests/

echo "=== ruff check ==="
ruff check custom_components/ashp_flow_steer/ tests/

echo "=== pytest ==="
python3 -m pytest

echo "=== Allt klart! ==="
