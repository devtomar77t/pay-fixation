from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render, get_object_or_404
from .engine import compute
from .models import Employee

@staff_member_required
def ledger(request, pk):
    emp = get_object_or_404(Employee, pk=pk)
    events = []
    for e in emp.events.select_related("level__commission"):
        c = e.level.commission
        events.append({"com": {k: getattr(c, k) for k in ("name", "method", "effective", "factor", "percent", "params")},
            "level": {"name": e.level.name, "step": e.level.step, "cells": e.level.numbers()},
            "rule": e.rule, "date": e.date, "pay": e.pay, "leave_days": e.leave_days})
    rows, error = compute(events)
    return render(request, "ledger.html", {"emp": emp, "rows": rows, "error": error})
