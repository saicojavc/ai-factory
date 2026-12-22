#!/usr/bin/env python3
"""Informe del libro de operación sin modelo (cron no_agent)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tr_daily
raise SystemExit(tr_daily.report())
