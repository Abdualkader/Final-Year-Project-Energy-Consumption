#!/usr/bin/env bash
# ==============================================================================
# EnerVision — Universal Unix / macOS / Linux Quick Launcher
# ==============================================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
chmod +x "$SCRIPT_DIR/setup_and_run_mac.sh" 2>/dev/null || true
exec "$SCRIPT_DIR/setup_and_run_mac.sh" "$@"
