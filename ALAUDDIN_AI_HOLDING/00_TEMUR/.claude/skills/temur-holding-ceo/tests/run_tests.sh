#!/usr/bin/env bash
exec bash "$(cd "$(dirname "$0")" && pwd)/../../../../tests/run_tests.sh"
