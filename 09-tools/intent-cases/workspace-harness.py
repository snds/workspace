"""workspace-harness.py's intent cases: what tokens.budget is meant to catch — an always-loaded
file past its byte ceiling, the Codex window overrun or squeezed, and a traversal over its token
budget. The token lane reads the whole live workspace, so these call its functions: the budgets and
ceilings are set by each case, never read from today's numbers."""


def _bytes(tool, tmp, size, cap):
    if size is not None:
        (tmp / "AGENTS.md").write_text("x" * size, encoding="utf-8")
    r = tool.check_always_loaded_bytes(tmp, {"AGENTS.md": cap})
    return r["over"]


def under(tool, tmp):
    over = _bytes(tool, tmp, 100, 100)
    return f"over={over}", over == []


def over(tool, tmp):
    over = _bytes(tool, tmp, 101, 100)
    return f"over={over}", over == ["AGENTS.md: 101 bytes over ceiling 100"]


def missing(tool, tmp):
    over = _bytes(tool, tmp, None, 100)
    return f"over={over}", over == []


def codex(agents, beacon, baseline):
    def run(tool, tmp):
        b = tool.CODEX_BEACONS[0]
        fails, warns = tool.codex_window({"AGENTS.md": agents, b: beacon}, baseline=baseline)
        return f"fails={len(fails)} warns={len(warns)}: {(fails + warns or [''])[0].split(' (')[0]}", (fails, warns)
    return run


def codex_case(cid, expect, agents, beacon, baseline, want_fails, want_warns):
    run = codex(agents, beacon, baseline)

    def call(tool, tmp):
        observed, (fails, warns) = run(tool, tmp)
        return observed, (len(fails), len(warns)) == (want_fails, want_warns)
    return {"id": cid, "expect": expect, "call": call}


def budgets(scale, want_failed):
    """run_tokens against every budget set to `scale` (0: everything over; huge: nothing over).
    The byte ceilings are held clean so only the token budgets decide."""
    def call(tool, tmp):
        tool.BUDGETS = {k: scale for k in tool.BUDGETS}
        tool.check_always_loaded_bytes = lambda *a, **k: {"sizes": {}, "over": [], "warnings": []}
        r = tool.run_tokens()
        keys = sorted(line.split(":")[0] for line in r["over_budget"])
        return f"failed={r['failed']} over={keys}", r["failed"] == want_failed and (bool(keys) == bool(want_failed))
    return call


CASES = [
    {"id": "tokens.budget/bytes-at-ceiling", "expect": "an always-loaded file exactly at its ceiling passes", "call": under},
    {"id": "tokens.budget/bytes-over", "expect": "one byte over an always-loaded file's ceiling fails, naming it", "call": over},
    {"id": "tokens.budget/bytes-missing", "expect": "a ceiling for a file that isn't there is not a failure", "call": missing},
    codex_case("tokens.budget/codex-over", "AGENTS.md plus the Codex beacon over the 32 KiB window fails",
               32_000, 1_000, 26_000, 1, 0),
    codex_case("tokens.budget/codex-squeezed-grew", "under 3 KiB headroom fails when AGENTS.md grew past its baseline",
               28_000, 2_000, 27_000, 1, 0),
    codex_case("tokens.budget/codex-squeezed-held", "under 3 KiB headroom only warns while AGENTS.md is at its baseline",
               28_000, 2_000, 28_000, 0, 1),
    codex_case("tokens.budget/codex-roomy", "ample headroom is neither a failure nor a warning",
               20_000, 2_000, 20_000, 0, 0),
    {"id": "tokens.budget/over-budget", "expect": "a traversal over its token budget fails the lane, naming each budget",
     "call": budgets(0, 1)},
    {"id": "tokens.budget/within-budget", "expect": "within every budget the lane passes", "call": budgets(10**9, 0)},
]
