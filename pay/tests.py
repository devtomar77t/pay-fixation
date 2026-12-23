import json
from datetime import date
from pathlib import Path
from django.core.management import call_command
from django.test import TestCase
from .engine import compute
from .models import Level

class WorkbookRows(TestCase):
    def test_match_excel(self):
        call_command("seed")
        cases = json.loads((Path(__file__).parent / "cases.json").read_text())
        bad, total = [], 0
        for i, case in enumerate(cases):
            events = []
            for r in case:
                l = Level.objects.get(commission__name=r["com"], name=r["level"])
                c = l.commission
                events.append({"com": {k: getattr(c, k) for k in ("name", "method", "effective", "factor", "percent", "params")},
                    "level": {"name": l.name, "step": l.step, "cells": l.numbers()}, "rule": r["rule"], "pay": r["pay"],
                    "date": date.fromisoformat(r["date"]) if r["date"] else None, "leave_days": r["leave"]})
            rows, err = compute(events)
            total += len(case)
            if err: bad.append((i, err))
            bad += [(i, n + 1, w["want"], g["pay"], w["wdate"], str(g["date"])) for n, (w, g) in enumerate(zip(case, rows))
                    if (w["want"], w["wdate"]) != (g["pay"], str(g["date"]))]
        print("rows checked:", total, "mismatches:", bad)
        self.assertEqual(bad, [])
