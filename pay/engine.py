"""Pay rules. No Django here. Numbers come from the database."""
from datetime import date, timedelta
from decimal import Decimal as D, ROUND_HALF_UP, ROUND_FLOOR, ROUND_CEILING

RULES = [("start", "Initial / manual pay"), ("revise", "Pay commission revision"), ("increment", "Increment"),
    ("none", "No increment"), ("sg", "Selection grade (SG)"), ("ssg", "Senior selection grade (SSG)"),
    ("ssg22a", "SSG with option 22A"), ("acp", "ACP"), ("acp22a", "ACP with option 22A"), ("two", "22B two increments"),
    ("promo_up", "Promotion, higher pay"), ("promo_same", "Promotion, same scale"),
    ("after_acp", "Promotion after ACP (22A)"), ("lowest", "Lowest pay of level")]

def r100(x): return int((D(x) / 100).quantize(D(1), ROUND_HALF_UP)) * 100
def rnd(x): return int(D(x).quantize(D(1), ROUND_HALF_UP))
def up10(x): return int((D(x).to_integral_value(ROUND_FLOOR) / 10).to_integral_value(ROUND_CEILING)) * 10

def cell(level, target, strict=False):
    for c in level["cells"]:
        if c > target or (c == target and not strict):
            return c
    raise ValueError(f"{level['name']}: no table stage for {target}; add it in Levels")

def auto_date(com, rule, prev):
    if rule == "revise":
        return com["effective"]
    if rule not in ("increment", "none", "two") or not prev:
        raise ValueError("enter the date for this event")
    d = prev["date"]
    if com["method"] == "sixth":  # next 1 July
        return date(d.year if d < date(d.year, 7, 1) else d.year + 1, 7, 1)
    return date(d.year + 1, d.month, 1)

def pay_for(com, level, rule, hist):
    if not hist:
        raise ValueError("the first event must be 'Initial / manual pay'")
    prev, m = hist[-1], com["method"]
    p, pct = prev["pay"], D(com["percent"]) / 100
    step = lambda x: x + up10(x * pct)
    two_back = None
    if rule == "two" and m in ("sixth", "matrix"):
        if len(hist) < 2:
            raise ValueError("22B needs the promotion/ACP row directly above and one row before it")
        two_back = hist[-2]
    if rule == "none":
        return p if m in ("sixth", "matrix") else cell(level, p)
    if m == "sixth":
        gp = int(level["name"])
        diff = lambda row: gp - int(row["level"])
        if rule == "revise": return gp + up10(p * D(com["factor"]))
        if rule in ("increment", "sg"): return step(p)
        if rule == "acp" or rule == "promo_up": return step(p) + diff(prev)
        if rule in ("ssg", "acp22a", "after_acp"): return p + diff(prev)
        if rule == "promo_same": return p
        if rule == "two": return step(step(two_back["pay"])) + diff(two_back)
    elif m == "matrix":
        if rule == "revise": return cell(level, p * D(com["factor"]))
        if rule == "increment": return cell(level, p, strict=True)
        if rule in ("acp", "promo_up"): return cell(level, r100(p * (1 + pct)))
        if rule in ("acp22a", "after_acp"): return cell(level, p, strict=True)
        if rule == "promo_same": return cell(level, p)
        if rule == "two": return cell(level, r100(r100(two_back["pay"] * (1 + pct)) * (1 + pct)))
        if rule == "lowest": return level["cells"][0]
    else:  # 4th and 5th CPC, fixed stages
        if rule in ("increment", "sg", "two"): return cell(level, p + level["step"])
        if rule == "lowest": return level["cells"][0]
        if rule == "promo_up" and m == "old5": return cell(level, r100(p * (1 + pct)))
        if rule in ("ssg", "ssg22a", "promo_up", "promo_same", "after_acp"): return cell(level, p)
        if rule == "revise" and m == "old5":
            k = com["params"]
            total = (p + rnd(p * D(str(k["da"]))) + k["interim"]
                     + max(k["ir_min"], rnd(p * D(str(k["ir"])))) + rnd(p * D(str(k["fitment"]))))
            return cell(level, total, strict=True)
    raise ValueError(f"rule '{rule}' is not defined for this pay commission; use manual pay")

def compute(events):
    """events: dicts with com, level, rule, date, pay, leave_days (in order)."""
    hist = []
    for n, e in enumerate(events, 1):
        com, level, rule = e["com"], e["level"], e["rule"]
        try:
            when = e["date"] or auto_date(com, rule, hist[-1] if hist else None)
            if rule == "start":
                if not e["pay"]: raise ValueError("enter the pay")
                pay = e["pay"]
            else:
                pay = pay_for(com, level, rule, hist)
        except ValueError as err:
            return hist, f"Row {n}: {err}"
        hist.append({"date": when + timedelta(days=e["leave_days"]), "pay": pay, "level": level["name"],
                     "com": com["name"], "rule": dict(RULES)[rule]})
    return hist, None
