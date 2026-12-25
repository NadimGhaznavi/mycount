#!/bin/sh
set -eu
python3 -m venv .venv
.venv/bin/python -m pip install --require-hashes --only-binary=:all: -r deployment/requirements.txt
export PYTHONPATH=tests
exec .venv/bin/python -B -m unittest -q test_collector_http test_visit_payload test_visitor_address test_db_mgr
