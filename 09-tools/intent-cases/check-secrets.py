"""check-secrets.py's intent cases: what secrets.none is meant to catch in tracked files.

Every planted value is assembled at run time, so this file never holds a secret's shape itself
(check-secrets scans it too). The output names a path, a line and a rule, never the value."""

SHAPES = {
    "private-key": "-----BEGIN " + "RSA PRIVATE" + " KEY-----",
    "aws-access-key": "AK" + "IA" + "Q" * 16,
    "github-pat": "github" + "_pat_" + "a1" * 21,
    "github-token": "gh" + "p_" + "b2" * 18,
    "slack-token": "xo" + "xb-" + "1234567890-abcdef",
    "anthropic-key": "sk-" + "ant-" + "c3" * 11,
    "openai-proj-key": "sk-" + "proj-" + "d4" * 11,
}

CLEAN = {"README.md": "# Notes\n\nNothing secret here; sk-ant is only a prefix.\n",
         "03-skills/x/SKILL.md": "---\nname: x\n---\n# X\n"}


def planted(rule):
    return {"id": f"secrets.none/{rule}", "expect": f"a tracked {rule} fails, named by path, line and rule only",
            "files": {**CLEAN, "notes.md": f"# Notes\nkey = {SHAPES[rule]}\n"}, "git": True, "exit": 1,
            "shows": [f"notes.md:2 {rule}", "secret scan FAILED — 1 hit(s)"], "hides": [SHAPES[rule]]}


CASES = [
    {"id": "clean", "expect": "tracked files with no secret shape pass", "files": CLEAN, "git": True,
     "exit": 0, "shows": ["OK check-secrets — no known secret shapes in tracked files"]},
    *[planted(rule) for rule in SHAPES],
    {"id": "secrets.none/untracked", "expect": "an untracked file isn't scanned (only what git would publish)",
     "files": CLEAN, "git": True, "then": {"scratch.txt": SHAPES["aws-access-key"] + "\n"},
     "exit": 0, "shows": ["OK check-secrets"]},
    {"id": "secrets.none/skipped-paths", "expect": "_archive/, *.example and lockfiles are skipped",
     "files": {**CLEAN, "_archive/old.md": SHAPES["github-token"] + "\n",
               ".env.example": "KEY=" + SHAPES["anthropic-key"] + "\n",
               "package-lock.json": '{"k": "' + SHAPES["slack-token"] + '"}\n'},
     "git": True, "exit": 0, "shows": ["OK check-secrets"]},
    {"id": "secrets.none/no-git", "expect": "outside a git checkout the portable layers are still scanned",
     "files": {**CLEAN, "03-skills/x/SKILL.md": "# X\n" + SHAPES["openai-proj-key"] + "\n"},
     "exit": 1, "shows": ["03-skills/x/SKILL.md:2 openai-proj-key"]},
]
