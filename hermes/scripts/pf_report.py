#!/usr/bin/env python3
"""Informe de cartera sin modelo (cron no_agent)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pf_daily
raise SystemExit(pf_daily.report())
