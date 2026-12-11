#!/usr/bin/env bash
# ==============================================================================
# EnerVision — macOS Quick Launcher
# Analogous to run.bat on Windows
# ==============================================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
chmod +x "$SCRIPT_DIR/setup_and_run_mac.sh" 2>/dev/null || true
exec "$SCRIPT_DIR/setup_and_run_mac.sh" "$@"
