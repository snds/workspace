#!/usr/bin/env python3
"""Negative fixtures: each detector must FAIL a planted defect.

The live-tree validators only see a healthy checkout. A broken detector looks
green forever. This harness plants small broken trees and asserts errors.
Pattern: vault-retrieve.py --eval.

Usage:
  python3 09-tools/test-validators.py                       # every class
  python3 09-tools/test-validators.py TestSurfaces TestWsHook  # named classes only
  python3 09-tools/test-validators.py --strict-skips TestIdentity

Exit: 0 green · 1 a test failed · 2 unknown class name · 3 a test skipped under
--strict-skips (a device measure that silently SKIPs is not a pass).
"""

from __future__ import annotations

import datetime as dt
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT_DIR = TOOLS.parent
sys.path.insert(0, str(TOOLS))
import win_compat  # noqa: E402 - sibling; inert off Windows


def _windows_test_guard() -> None:
    """On Windows only: fixtures run in a throwaway home, and a test that needs a capability this
    machine lacks skips with the reason. Off Windows this does nothing, so a failed symlink stays red."""
    if not win_compat.is_windows():
        return
    win_compat.enter_sandbox()
    real_run = subprocess.run

    def run_or_skip(*a, **kw):
        r = real_run(*a, **kw)
        out = "".join(s if isinstance(s, str) else (s or b"").decode(errors="replace") for s in (r.stdout, r.stderr))
        if win_compat.is_skip(r.returncode, out):
            raise unittest.SkipTest(win_compat.skip_reason(out))
        return r

    subprocess.run = run_or_skip


def load(name: str):
    """Load a 09-tools module by stem ("nightly") or a repo-relative path
    ("00-bootstrap/doctor/render_shims.py")."""
    if "/" in name or name.endswith(".py"):
        path = ROOT_DIR / name
        name = path.stem
    else:
        path = TOOLS / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    # Python 3.14 dataclasses look up sys.modules[cls.__module__] during decorate.
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def urllib_opener_no_proxy():
    """An opener that never routes a loopback stub through an environment proxy."""
    import urllib.request
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


class TestWindowsWalls(unittest.TestCase):
    """Walls that were silently off on Windows, and the guarantee that the skip protocol stays Windows-only."""

    def test_is_under_understands_this_os_separators(self):
        pr = load("profile_resolve")
        self.assertTrue(pr._is_under("/work/acme/x", "/work/acme"))
        self.assertFalse(pr._is_under("/work/acme-other/x", "/work/acme"))
        if os.name == "nt":
            self.assertTrue(pr._is_under(r"C:\work\acme\x", r"C:\work\acme"))
            self.assertTrue(pr._is_under("c:/WORK/acme/x", r"C:\work\acme"))
        else:
            self.assertFalse(pr._is_under(r"/work\acme", "/work"), "a backslash is a file name character here")

    @unittest.skipUnless(os.name == "nt", "Windows only: POSIX reads the passwd database")
    def test_real_home_guard_ignores_the_environment(self):
        pin = load("00-bootstrap/doctor/pin_lib.py")
        real = pin.passwd_home()
        fake = {"HOME": tempfile.gettempdir(), "USERPROFILE": tempfile.gettempdir()}
        from unittest import mock
        with mock.patch.dict(os.environ, fake):
            self.assertEqual(pin.passwd_home(), real, "an environment variable must not move the guard")
            self.assertTrue(pin.is_real_home(real / "Documents"))

    def test_skip_protocol_needs_windows_a_stated_reason_and_exit_3(self):
        said = f"x{chr(10)}{win_compat.SKIP_MARK} why{chr(10)}"
        self.assertFalse(win_compat.is_skip(1, said), "a failure that mentions a skip stays a failure")
        self.assertFalse(win_compat.is_skip(win_compat.SKIP_EXIT, "no reason"), "exit 3 alone is not a skip")
        self.assertEqual(win_compat.is_skip(win_compat.SKIP_EXIT, said), os.name == "nt", "off Windows exit 3 stays not green")
        if os.name != "nt":
            self.assertIsNone(win_compat.symlink_gap())
            self.assertEqual(win_compat.chain_env(), {})


class TestValidatorFixtures(unittest.TestCase):
    def test_workspace_rejects_unindexed_knowledge(self):
        vw = load("validate-workspace")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            kdir = root / "08-knowledge" / "research"
            kdir.mkdir(parents=True)
            (kdir / "orphan-entry.md").write_text("# Orphan\n", encoding="utf-8")
            index = root / "08-knowledge" / "_INDEX.md"
            index.write_text("# Index\nNo mention of the orphan.\n", encoding="utf-8")
            errors = []
            vw.check_knowledge(
                errors,
                knowledge_dir=root / "08-knowledge",
                knowledge_index=index,
                root=root,
            )
            self.assertTrue(any("orphan-entry" in e for e in errors), errors)

    def test_workspace_rejects_unindexed_memory(self):
        vw = load("validate-workspace")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            mdir = root / "06-context" / "memory"
            mdir.mkdir(parents=True)
            (mdir / "fact-orphan.md").write_text("# Orphan fact\n", encoding="utf-8")
            index = mdir / "MEMORY.md"
            index.write_text("# Memory\n", encoding="utf-8")
            errors = []
            vw.check_memory(errors, memory_dir=mdir, memory_index=index)
            self.assertTrue(any("fact-orphan" in e for e in errors), errors)

    def test_workspace_rejects_unlogged_archive(self):
        vw = load("validate-workspace")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            archive = root / "_archive"
            archive.mkdir()
            (archive / "lost-note.md").write_text("# Lost\n", encoding="utf-8")
            log = archive / "ARCHIVE-LOG.md"
            log.write_text("# Log\nNothing about lost-note.\n", encoding="utf-8")
            errors = []
            vw.check_archive(errors, archive=archive, archive_log=log, root=root)
            self.assertTrue(any("lost-note" in e for e in errors), errors)

    def test_workspace_rejects_missing_adapter(self):
        vw = load("validate-workspace")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            errors = []
            vw.check_adapters(errors, root=root, files=["GEMINI.md"], configs=[])
            self.assertTrue(any("missing tool adapter: GEMINI.md" in e for e in errors), errors)

    def test_workspace_rejects_adapter_without_contract(self):
        vw = load("validate-workspace")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "GEMINI.md").write_text("# Gemini\nDo whatever.\n", encoding="utf-8")
            errors = []
            vw.check_adapters(errors, root=root, files=["GEMINI.md"], configs=[])
            self.assertTrue(any("AGENTS.md" in e for e in errors), errors)
            self.assertTrue(any("close-out" in e for e in errors), errors)

    def test_new_surface_row_adapters_reach_both_scripts(self):
        """W2-0: a new surfaces.json row with adapters is picked up by validate-workspace.py and
        evaluate-surface-trajectories.py with no edit to either script."""
        vw = load("validate-workspace")
        traj = load("evaluate-surface-trajectories")
        live = json.loads((ROOT_DIR / "02-shared-references" / "surfaces.json").read_text(encoding="utf-8"))
        before_md, before_cfg = vw.adapter_lists(live)
        self.assertEqual(set(before_md) | set(before_cfg), set(vw.ADAPTER_MD) | set(vw.ADAPTER_CONFIG))
        self.assertIn("PERPLEXITY.md", traj.HOOKLESS_ADAPTERS)
        table = json.loads(json.dumps(live))
        table["surfaces"].append({"id": "new-agent", "dialect": "none", "hookable": False,
                                  "adapters": [{"path": "NEWAGENT.md", "role": "md"},
                                               {"path": ".newagent.toml", "role": "config"}]})
        md, cfg = vw.adapter_lists(table)
        self.assertEqual((md[:-1], md[-1], cfg[-1]), (before_md, "NEWAGENT.md", ".newagent.toml"))
        self.assertEqual(traj.hookless_adapters(table)[-1], "NEWAGENT.md")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "02-shared-references").mkdir()
            (root / "02-shared-references" / "surfaces.json").write_text(json.dumps(table), encoding="utf-8")
            errors = []
            vw.check_adapters(errors, root=root)
            self.assertIn("missing tool adapter: NEWAGENT.md", errors)
            self.assertIn("missing tool adapter config: .newagent.toml", errors)

    def test_links_rejects_dangling_related(self):
        vl = load("validate-links")
        with tempfile.TemporaryDirectory() as td:
            skills = Path(td) / "03-skills"
            a = skills / "aaa"
            a.mkdir(parents=True)
            (a / "SKILL.md").write_text(
                "---\nname: aaa\n---\n\n## Related\n- hub → [[ghost-skill]]\n",
                encoding="utf-8",
            )
            recs, aliases = vl.load_skills(skills)
            errors, _warnings = vl.collect_findings(recs, aliases)
            self.assertTrue(any("dangling" in e and "ghost-skill" in e for e in errors), errors)

    def test_links_rejects_missing_reciprocal(self):
        vl = load("validate-links")
        with tempfile.TemporaryDirectory() as td:
            skills = Path(td) / "03-skills"
            (skills / "aaa").mkdir(parents=True)
            (skills / "bbb").mkdir(parents=True)
            (skills / "aaa" / "SKILL.md").write_text(
                "---\nname: aaa\n---\n\n## Related\n- hub → [[bbb]]\n",
                encoding="utf-8",
            )
            (skills / "bbb" / "SKILL.md").write_text(
                "---\nname: bbb\n---\n\n## Related\n",
                encoding="utf-8",
            )
            recs, aliases = vl.load_skills(skills)
            errors, _warnings = vl.collect_findings(recs, aliases)
            self.assertTrue(any("not reciprocated" in e for e in errors), errors)

    def test_integrity_rejects_dangling_wikilink(self):
        vi = load("validate-integrity")
        errs = vi.dangling_wikilinks(
            "note.md",
            "See [[zz-fixture-ghost-note-xyz]].",
            names=set(),
            root=Path(tempfile.gettempdir()),
        )
        self.assertTrue(any("zz-fixture-ghost-note-xyz" in e for e in errs), errs)

    def test_integrity_skips_vendored_copilot_not_vault(self):
        vi = load("validate-integrity")
        self.assertTrue(vi.excluded_from_scan("copilot/skills/obsidian-markdown/SKILL.md"))
        self.assertTrue(vi.excluded_from_scan("copilot/skills/obsidian-markdown/references/EMBEDS.md"))
        self.assertFalse(vi.excluded_from_scan("03-skills/qa/SKILL.md"))
        self.assertFalse(vi.excluded_from_scan("08-knowledge/design/centric-plm-design-system.md"))
        self.assertFalse(vi.excluded_from_scan(".claude/skills/session-end/SKILL.md"))

    def test_integrity_rejects_name_dir_mismatch(self):
        vi = load("validate-integrity")
        err = vi.skill_name_dir_error(
            "03-skills/foo/SKILL.md",
            "foo",
            "---\nname: bar\n---\n",
        )
        self.assertIsNotNone(err)
        self.assertIn("bar", err)
        self.assertIn("foo", err)

    def test_capabilities_rejects_missing_reciprocity(self):
        vc = load("validate-capabilities")
        cap = {
            "kind": "mcp",
            "provides": "x",
            "detect": {},
            "install": {},
            "fallback": "degrade",
            "powers": [],
        }
        errors, _warnings = vc.check_contract(
            {"figma-mcp": cap},
            {"lead-ui-designer": {"requires": ["figma-mcp"]}},
            "figma-mcp is documented in prose",
        )
        self.assertTrue(any("reciprocity" in e for e in errors), errors)

    def test_capabilities_accepts_reciprocal_pair(self):
        vc = load("validate-capabilities")
        cap = {
            "kind": "mcp",
            "provides": "x",
            "detect": {},
            "install": {},
            "fallback": "degrade",
            "powers": ["lead-ui-designer"],
        }
        errors, warnings = vc.check_contract(
            {"figma-mcp": cap},
            {"lead-ui-designer": {"requires": ["figma-mcp"]}},
            "figma-mcp is documented in prose",
        )
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_vault_health_rejects_dangling_relation(self):
        vh = load("vault-health")
        text = (
            "---\n"
            "relations:\n"
            "  builds-on:\n"
            "    - \"[[ghost-note]]\"\n"
            "---\n"
            "# Hi\n"
        )
        dang = vh.dangling_relations(text, known_stems={"other"})
        self.assertEqual(dang, ["ghost-note"])

    def test_registry_parses_wrapped_flow_list(self):
        br = load("build-registry")
        fm = br.parse_frontmatter(
            "---\nname: wrap\ntriggers: [foo, bar,\n  baz]\n---\n"
        )
        self.assertEqual(fm.get("triggers"), ["foo", "bar", "baz"])

    def test_routing_string_triggers_are_not_characters(self):
        ev = load("evaluate-skill-routing")
        self.assertEqual(
            ev._as_terms("[career-ops, career ops, portal scanner,"),
            ["career-ops", "career ops", "portal scanner"],
        )
        self.assertEqual(ev._as_terms("single"), ["single"])

    def test_routing_lint_rejects_stopword_trigger(self):
        ev = load("evaluate-skill-routing")
        original = ev.load_registry
        ev.load_registry = lambda: {"fake-skill": ["a", "ok"]}
        try:
            errors = ev.lint_triggers()
        finally:
            ev.load_registry = original
        self.assertTrue(any("stopword" in e and "fake-skill" in e for e in errors), errors)

    def test_routing_lint_rejects_filler_phrases_in_every_source(self):
        """/optimize 2026-10-14: `the game`, `who is this for` and the curated `what should i use for` fired
        on ordinary sentences while the single-token lint passed."""
        ev = load("evaluate-skill-routing")
        saved = ev.load_registry, ev.load_index_triggers, ev.load_curated
        ev.load_registry = lambda: {"fake-skill": ["the game", "who is this for", "legion game"]}
        ev.load_index_triggers = lambda: {"fake-note": ["what should i do"]}
        ev.load_curated = lambda: {"what should i use for": "x", "which model": "x"}
        try:
            errors = ev.lint_triggers()
        finally:
            ev.load_registry, ev.load_index_triggers, ev.load_curated = saved
        for needle in ("`the game` on fake-skill", "`who is this for` on fake-skill",
                       "`what should i do` on [[fake-note]]", "curated route `what should i use for`"):
            self.assertTrue(any(needle in e for e in errors), (needle, errors))
        self.assertFalse(any("legion game" in e or "which model" in e for e in errors), errors)

    def test_routing_detects_missing_expected_skill(self):
        ev = load("evaluate-skill-routing")
        errors = ev.eval_case(
            {
                "id": "planted-miss",
                "utterance": "hello world with no skill words",
                "expect_skills": ["does-not-exist-skill"],
            }
        )
        self.assertTrue(any("does-not-exist-skill" in e for e in errors), errors)

    def test_routing_article_does_not_load_career_ops(self):
        ev = load("evaluate-skill-routing")
        errors = ev.eval_case(
            {
                "id": "article-a",
                "utterance": "continually run whenever it makes the most sense during a session",
                "forbid_skills": ["career-ops-job-search", "job-search-strategist"],
            }
        )
        self.assertEqual(errors, [])


class TestIntentRun(unittest.TestCase):
    SAMPLE = """---
profile: personal-solo
approval: pending
---

# Spec

## Fidelity / acceptance checklist

- [ ] tests -- measure: python3 -c 'print(1)'
- [ ] no cmd

## Task graph

| id | role | skill / specialist | isolation | depends_on | status | evidence |
|---|---|---|---|---|---|---|
| T0 | coordinator | intent-coordination | n/a | - | | spec |
| T1 | implementor | design-engineer | worktree | T0 | | code |
"""

    @staticmethod
    def _isolated_env(home):
        return {"HOME": str(home), "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}

    def test_gate_blocks_pending_approval(self):
        ir = load("intent-run")
        spec = ir.parse_spec(self.SAMPLE)
        self.assertFalse(ir.approval_ok(spec["meta"]))
        self.assertEqual(ir.ready_implementors(spec), [])

    def test_ready_after_approval(self):
        ir = load("intent-run")
        spec = ir.parse_spec(self.SAMPLE.replace("approval: pending", "approval: approved 2026-09-04 by Sean"))
        self.assertTrue(ir.approval_ok(spec["meta"]))
        ready = ir.ready_implementors(spec)
        self.assertEqual(len(ready), 1)
        self.assertEqual(ready[0]["id"], "T1")
        self.assertEqual(spec["checks"][0]["measure"], "python3 -c 'print(1)'")
        self.assertEqual(spec["checks"][1]["measure"], "")

    def test_self_test_passes(self):
        import subprocess
        with tempfile.TemporaryDirectory() as td:
            env = dict(os.environ, **self._isolated_env(td))
            r = subprocess.run([sys.executable, str(TOOLS / "intent-run.py"), "--self-test"],
                               capture_output=True, text=True, env=env, timeout=300)
        self.assertEqual(r.returncode, 0, r.stdout[-2000:] + r.stderr[-2000:])

    def test_frontmatter_and_approval_grammar(self):
        ir = load("intent-run")

        def fm(line):
            meta, _, comments = ir._split_frontmatter_ex("---\n" + line + "\n---\n")
            return meta, comments

        meta, comments = fm("approval: approved via PR 12")
        self.assertEqual(meta["approval"], "approved via PR 12")
        self.assertEqual(ir.approval_detail(meta, comments)["pr"], 12)
        meta, comments = fm('approval: "approved via PR #12"')
        self.assertEqual(meta["approval"], "approved via PR #12")
        self.assertEqual(ir.approval_detail(meta, comments)["errors"], [])
        meta, comments = fm("approval: approved via PR #12")
        self.assertEqual(comments["approval"], "#12")
        self.assertTrue(ir.approval_detail(meta, comments)["errors"])
        self.assertTrue(any(level == "ERROR" for level, _ in ir.lint_spec(
            {"meta": meta, "meta_comments": comments})))
        self.assertEqual(fm("blocked_by: x#F-003")[0]["blocked_by"], "x#F-003")
        self.assertEqual(fm("profile: personal-solo # c")[0]["profile"], "personal-solo")
        det = ir.approval_detail(fm("approval: approved 2026-09-22 by Sean (chat 'go')")[0])
        self.assertEqual((det["kind"], det["by"], det["grammar_ok"]), ("approved", "Sean", True))

    def test_escaped_pipe_and_measure_delimiter(self):
        ir = load("intent-run")
        rows = ir._parse_table("| a | b |\n|---|---|\n| (foo\\|bar) | z |\n")
        self.assertEqual(rows, [{"a": "(foo|bar)", "b": "z"}])
        spec = ir.parse_spec("---\nprofile: p\n---\n## Fidelity / acceptance checklist\n\n"
                             "- [ ] x -- measure: python3 a.py -- signal: y\n")
        self.assertEqual(spec["checks"][0]["measure"], "python3 a.py")

    def test_no_git_write_invariant(self):
        ir = load("intent-run")
        self.assertEqual(ir.git_write_violations((TOOLS / "intent-run.py").read_text(encoding="utf-8")), [])
        self.assertTrue(ir.git_write_violations("import subprocess\nsubprocess.run(['git','commit'])\n"))

    def test_verify_human_and_injection_never_run(self):
        import contextlib
        import io
        import subprocess
        from unittest import mock
        ir = load("intent-run")
        with tempfile.TemporaryDirectory() as tds:
            td = Path(tds).resolve()
            with mock.patch.dict(os.environ, self._isolated_env(td)):
                repo = td / "repo"
                (repo / "09-tools").mkdir(parents=True)
                subprocess.run(["git", "init", "-q", "-b", "main"], cwd=repo, check=True, timeout=30)
                (repo / "09-tools" / "ok.py").write_text("raise SystemExit(0)\n", encoding="utf-8")
                subprocess.run(["git", "add", "09-tools/ok.py"], cwd=repo, check=True, timeout=30)
                pwned, human = td / "pwned", td / "human"
                spec = td / "spec.md"
                spec.write_text(
                    "---\nprofile: personal-solo\napproval: approved 2026-01-01 by Fixture\n---\n"
                    "## Fidelity / acceptance checklist\n\n"
                    "- [ ] ok -- measure: python3 09-tools/ok.py\n"
                    f"- [ ] injected -- measure: python3 09-tools/x.py; touch {pwned}\n"
                    f"- [ ] person -- measure: human: touch {human}\n", encoding="utf-8")
                results = set()
                for automated in (True, False):
                    buf = io.StringIO()
                    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
                        rc = ir.cmd_verify(spec, True, str(repo), automated=automated)
                    results.add((automated, rc))
                    self.assertFalse(pwned.exists(), buf.getvalue())
                    self.assertFalse(human.exists(), buf.getvalue())
                    self.assertIn("HUMAN: person", buf.getvalue())
                self.assertIn((True, 2), results)
                self.assertIn((False, 1), results)

    def test_automated_context_fail_closed_and_claudecode_tty(self):
        ir = load("intent-run")

        def boom():
            raise ImportError("absent")

        self.assertTrue(ir.automated_context(loader=boom)[0])
        tty = {"stdin": True, "stdout": True}
        fake = ir.automated_context(env={"CLAUDECODE": "1"}, ancestry=[], isatty=tty,
                                    loader=lambda: ir._FakeResolver)
        self.assertTrue(fake[0])
        if (TOOLS / "profile_resolve.py").is_file():
            pr = load("profile_resolve")
            self.assertTrue(ir.automated_context(env={"CLAUDECODE": "1"}, ancestry=[], isatty=tty,
                                                 loader=lambda: pr)[0])
            self.assertTrue(ir.automated_context(env={"CI": "1"}, ancestry=[], isatty=tty,
                                                 loader=lambda: pr)[0])

    def test_scope_audit_held_and_integrator_paths(self):
        import contextlib
        import io
        from unittest import mock
        ir = load("intent-run")
        with tempfile.TemporaryDirectory() as tds:
            td = Path(tds).resolve()
            with mock.patch.dict(os.environ, self._isolated_env(td)):
                spec = td / "INTENT-fixture.md"
                spec.write_text((TOOLS / "fixtures" / "intent_run" / "synthetic-spec.md")
                                .read_text(encoding="utf-8"), encoding="utf-8")

                def run(files, name):
                    repo, env = ir._new_repo(td, name)
                    h = ir._History(repo, env)
                    b0 = h.commit("main", "base", {"README.md": "x\n"})
                    tip = h.commit("intent/T2", "wave0(T2): work", files, frm=b0)
                    h.flush()
                    merged = dict(files, **{"tools/test-validators.py": "# w9\n"})
                    h.commit("main", "wave0(T9a): merge intent/T2", merged, frm=b0, merge=tip)
                    h.flush()
                    buf = io.StringIO()
                    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
                        rc = ir.cmd_scope_audit(spec, task=None, rev=None, wave_merges=True,
                                                ref="main", root=str(repo))
                    return rc, buf.getvalue()

                rc, out = run({"tools/beta.py": "b\n"}, "ok")
                self.assertEqual(rc, 0, out)
                rc, out = run({"tools/beta.py": "b\n", "held/x.md": "x\n"}, "held")
                self.assertEqual(rc, 1, out)
                self.assertIn("held: held/x.md", out)

    # H4/H5 — synthetic owners only (pat-sample personal, acme-corp employer), temp HOME, real git repos.
    def _run_case(self, name):
        from unittest import mock
        ir = load("intent-run")
        with tempfile.TemporaryDirectory() as td:
            with mock.patch.dict(os.environ, self._isolated_env(td)):
                getattr(ir, name)()

    def test_project_frame_neutral_render_and_claude_refusal(self):
        self._run_case("_st_project_frame")

    def test_project_inheritance_classes_cycle_depth_absent(self):
        self._run_case("_st_project_inheritance")

    def test_approval_provenance_trailers_and_employer_pr(self):
        self._run_case("_st_provenance")

    def test_approve_next_and_verify_record_outside_employer_repo(self):
        self._run_case("_st_approve_and_record")

    def test_project_intent_lint_is_lifecycle_scaled(self):
        ir = load("intent-run")
        fresh = ir.parse_intent(ir.render_project_intent(neutral=True))
        self.assertNotIn("profile:", ir.render_project_intent(neutral=True))
        self.assertFalse([m for lvl, m in ir.lint_intent(fresh) if lvl == "ERROR"])
        defined = ir.parse_intent(ir.render_project_intent(neutral=True, lifecycle="define"))
        self.assertTrue([m for lvl, m in ir.lint_intent(defined) if lvl == "ERROR"])
        built = ir.parse_intent(ir._fx_intent(lifecycle="build"))
        self.assertTrue(any("approval" in m for lvl, m in ir.lint_intent(built) if lvl == "ERROR"))


class TestRemediation(unittest.TestCase):
    """H8: recon card, findings register, packets, verdict (synthetic owners, temp HOME, real temp repos)."""

    DOGFOOD = ROOT_DIR / "07-projects" / "19-workspace-brain" / "docs" / "INTENT-remediation-2026-09.md"

    @classmethod
    def setUpClass(cls):
        cls.ir = load("intent-run")
        cls.ir._MEASURE_STDIO = subprocess.DEVNULL

    def _run(self, fn):
        from unittest import mock
        with tempfile.TemporaryDirectory() as home:
            env = {"HOME": home, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
            with mock.patch.dict(os.environ, env):
                fn()

    def test_register_lint_planted_cases(self):
        self._run(self.ir._st_remediation_lint)

    def test_unused_closure_warns_not_errors(self):
        base = (TOOLS / "fixtures" / "intent_run" / "remediation-spec.md").read_text(encoding="utf-8")
        self.assertEqual([m for lvl, m in self.ir.lint_remediation(self.ir.parse_spec(base)) if lvl == "WARN"], [])
        stale = base.replace("- C-002: judgment: Pat\n", "- C-002: judgment: Pat\n- C-003: judgment: Sam\n")
        self.assertNotEqual(stale, base)
        found = self.ir.lint_remediation(self.ir.parse_spec(stale))
        self.assertEqual([m for lvl, m in found if lvl == "ERROR"], [])
        self.assertTrue(any("C-003" in m and "no findings row" in m for lvl, m in found if lvl == "WARN"), found)

    def test_blocked_by_gate_and_loop_breaker(self):
        self._run(self.ir._st_remediation_gate_loop)

    def test_recon_claude_routes_employer_tree_byte_identical(self):
        """Claude chain on acme-corp → route, tree identical; Cursor → stdout only; pat-sample → docs/."""
        self._run(self.ir._st_remediation_recon)

    def test_golden_self_contained_packet(self):
        self._run(self.ir._st_remediation_packet)

    def test_branch_and_range_keyed_verdict(self):
        self._run(self.ir._st_remediation_verdict)

    def test_packet_leaning_shapes_are_refused(self):
        for text in ("see the spec for details", "read [[intent-spec]]", "open ~/notes.md",
                     "the plan is in .claude/state/held/x.md"):
            self.assertTrue(self.ir.packet_problems(text), text)
        golden = (TOOLS / "fixtures" / "intent_run" / "remediation-packet.golden.md").read_text(encoding="utf-8")
        self.assertEqual(self.ir.packet_problems(golden), [])

    def test_dogfood_register_is_lint_clean(self):
        spec = self.ir.load_spec(self.DOGFOOD)
        self.assertTrue(self.ir.is_remediation(spec))
        errors = [m for lvl, m in self.ir.lint_spec(spec) + self.ir.lint_remediation(spec, self.DOGFOOD)
                  if lvl == "ERROR"]
        self.assertEqual(errors, [])

    def test_evidence_grades_status_census(self):
        veg = load("validate-evidence-grades")
        self.assertEqual(veg._status_self_test(), [])
        self.assertLessEqual(len(veg.status_census()), veg.STATUS_CEILING)


class TestIntentScope(unittest.TestCase):
    """H9: write scope as task data — disjoint-wave lint, scope --branch/--range, --check-path, the
    per-profile active-task pointer and the report-only pre-write step (synthetic owners, temp HOME)."""

    @classmethod
    def setUpClass(cls):
        cls.ir = load("intent-run")
        cls.ir._MEASURE_STDIO = subprocess.DEVNULL
        cls.sc = cls.ir.intent_scope

    def _run(self, fn):
        from unittest import mock
        with tempfile.TemporaryDirectory() as home:
            env = {"HOME": home, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
            with mock.patch.dict(os.environ, env):
                return fn()

    def test_disjoint_wave_lint_and_gate(self):
        self._run(self.ir._st_scope_lint)

    def test_branch_and_range_scope(self):
        self._run(self.ir._st_scope_branch_range)

    def test_check_path_pointer_enforce_fail_open_budget(self):
        self._run(self.ir._st_scope_check_path)

    def test_employer_pointer_outside_repo_byte_identical(self):
        self._run(self.ir._st_scope_employer_pointer)

    def test_denylist_preserve_generated_contract_status(self):
        self._run(self.ir._st_scope_denylist_contract)

    def test_accelerator_parity_across_host_goldens(self):
        self._run(self.ir._st_scope_accelerator_parity)

    def test_lockfile_denylist_is_check_secrets_skip_names(self):
        self.assertEqual(set(self.sc.LOCKFILES), set(load("check-secrets").SKIP_NAMES))

    def test_scope_kernel_is_pinned(self):
        pin = load("00-bootstrap/doctor/pin_lib.py")
        self.assertIn("09-tools/intent_scope.py", pin.PINNED_PATHS)

    def test_pre_tool_scope_step_never_changes_the_guard_decision(self):
        """ws_hook: the scope report runs only after an allowing guard and changes neither the exit code
        nor stdout; the real guard's output is identical with and without an active task."""
        import contextlib
        import io
        from unittest import mock
        wh = load("ws_hook")
        wg_mod = __import__("wall_guard")

        def run(host, payload, home):
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stderr(err):
                rc = wh.handle_event(host, "pre-tool", payload, home=home, out=out)
            return rc, out.getvalue(), err.getvalue()

        def body():
            with tempfile.TemporaryDirectory() as tds:
                td = Path(tds).resolve()
                home = td / "home"
                repo = td / "ws"
                (repo / ".git").mkdir(parents=True)
                self.ir._ws_shape(repo)
                spec = repo / "docs" / "INTENT.md"
                spec.parent.mkdir(parents=True)
                spec.write_text(self.ir._scope_spec("| T1 | implementor | worktree | - | | src/** | |\n"),
                                encoding="utf-8")
                target = str(repo / "README.md")
                for golden, host in (("claude-code.write", "claude-code"), ("cursor.pre-tool-write", "cursor"),
                                     ("codex.apply-patch", "codex")):
                    payload = self.ir.scope_golden(golden, path=target, cwd=str(repo))
                    self.sc.clear_pointer(repo)
                    before = run(host, payload, home)
                    self.sc.write_pointer(repo, spec, "T1")
                    after = run(host, payload, home)
                    self.assertEqual(before[:2], after[:2], golden)       # rc and stdout unchanged
                    for decision, text in (("allow", ""), ("deny", '{"deny": true}')):
                        fake = (0, text, "", {"decision": decision})
                        with mock.patch.object(wg_mod, "run_hook", return_value=fake):
                            rc, out, err = run(host, payload, home)
                        self.assertEqual((rc, out.strip()), (0, text), (golden, decision))
                        self.assertEqual("ws-scope" in err, decision == "allow", (golden, decision, err))
                    with mock.patch.object(self.sc, "report_payload", side_effect=RuntimeError("boom")), \
                            mock.patch.object(wg_mod, "run_hook", return_value=(0, "", "", {"decision": "allow"})):
                        self.assertEqual(run(host, payload, home)[:2], (0, ""))   # a broken step fails open
                row = (repo / ".workspace" / "state" / "scope.jsonl").read_text(encoding="utf-8").splitlines()[-1]
                self.assertEqual(json.loads(row)["path"], "README.md")

        self._run(body)


class TestPromptRouteFollowthrough(unittest.TestCase):
    """Produce language must inject close-out; empty Layer 0 on work verbs must not be silent."""

    @classmethod
    def setUpClass(cls):
        cls.pr = load("prompt_route")
        cls.brain = cls.pr.resolve_brain_root(TOOLS.parent)
        if cls.brain is None:
            raise unittest.SkipTest("no portable workspace root")

    def test_figma_produce_injects_close_out(self):
        text = self.pr.route_prompt("build this in figma", self.brain)
        self.assertIn("close-out", text)
        self.assertIn("self-improve", text)
        self.assertIn("Project trigger detected", text)

    def test_implement_button_injects_close_out(self):
        text = self.pr.route_prompt("implement this button", self.brain)
        self.assertIn("close-out", text)
        self.assertIn("self-improve", text)

    def test_hub_hit_plus_work_verb_injects_close_out(self):
        text = self.pr.route_prompt("fix the spacing on this card", self.brain)
        self.assertIn("close-out", text)
        self.assertIn("self-improve", text)

    def test_ungrounded_work_verb_is_visible_miss(self):
        text = self.pr.route_prompt("make the primary button blue", self.brain)
        self.assertIn("Layer 0 missed", text)
        self.assertNotEqual(text, "")
        self.assertNotIn("Say that Layer 0 missed", text)

    def test_make_sure_is_not_a_miss(self):
        text = self.pr.route_prompt(
            "Make sure these are reliably wired across the workspace.",
            self.brain,
        )
        self.assertEqual(text, "")

    def test_greeting_stays_empty(self):
        text = self.pr.route_prompt("hello how are you today", self.brain)
        self.assertEqual(text, "")

    def test_produce_names_dispatch_cli(self):
        text = self.pr.route_prompt("build this in figma", self.brain)
        self.assertIn("close-out-dispatch.py", text)

    def test_layer0_miss_names_loadset_and_retrieve(self):
        text = self.pr.route_prompt("make the primary button blue", self.brain)
        self.assertIn("skill-loadset.py", text)
        self.assertIn("vault-retrieve.py", text)


class TestSkillLoadset(unittest.TestCase):
    def test_dashboard_palette_chain(self):
        sl = load("skill-loadset")
        result = sl.load_set("dark-mode palette for this dashboard")
        self.assertIn("uid-color-for-ui", result["load"])
        self.assertIn("design-foundations", result["load"])
        self.assertLess(
            result["load"].index("design-foundations"),
            result["load"].index("uid-color-for-ui"),
        )
        self.assertTrue(any(p.endswith("uid-color-for-ui/SKILL.md") for p in result["paths"]))
        self.assertIn("close-out-dispatch.py", result["close_out"])

    def test_self_test_cli(self):
        sl = load("skill-loadset")
        self.assertEqual(sl.self_test(), 0)


class TestCloseOutDispatch(unittest.TestCase):
    def test_check_covers_command_hubs(self):
        d = load("close-out-dispatch")
        self.assertEqual(d.check_table(), 0)

    def test_figma_splits_capture_from_assess(self):
        # A8 (2026-09-15): capture still needs MCP and stays an honest SKIP, but ASSESS is
        # now a real detector. Asserting both halves so neither can quietly regress — a
        # scripted "capture" would be a lie, and a skipped assess is the gap A8 closed.
        d = load("close-out-dispatch")
        plan = d.format_plan(["figma"])
        self.assertIn("figma-mcp-capture", plan)
        self.assertIn("SKIP `figma-mcp-capture`", plan)
        self.assertIn("CLI `figma-bind-probe.py --self-test`", plan)
        self.assertEqual(d._run_hubs(["lead-mobile-engineer"]), 2)  # _run_hubs: no receipt from a test

    def test_figma_probe_refuses_planted_violations(self):
        probe = load("figma-bind-probe")
        clean = json.loads((TOOLS / "fixtures"
                            / "figma-capture.clean.json").read_text(encoding="utf-8"))
        dirty = json.loads((TOOLS / "fixtures"
                            / "figma-capture.violations.json").read_text(encoding="utf-8"))
        self.assertEqual(probe.evaluate(clean)["failures"], [])
        self.assertTrue(probe.evaluate(dirty)["failures"])
        # Nothing to verify must never read as a pass.
        self.assertEqual(probe.evaluate({"system": "x"})["verified"], [])

    def test_from_prompt_figma(self):
        d = load("close-out-dispatch")
        data = json.loads(d.REGISTRY.read_text(encoding="utf-8"))
        hubs = d.hubs_for_prompt("build this in figma", data)
        self.assertIn("figma", hubs)

    # ---- H10: diff-computed gates, receipts, trailers, compliance, the card's CI line ----------

    _FAKE_GEN = ("import pathlib, sys\n"
                 "if pathlib.Path('stale').exists():\n"
                 "    print('registry stale: 03-skills/x/SKILL.md changed', file=sys.stderr); sys.exit(1)\n")
    _FAKE_TREE = ("import pathlib, sys\n"
                  "e = pathlib.Path('errors.txt')\n"
                  "lines = [x for x in e.read_text().splitlines() if x.strip()] if e.exists() else []\n"
                  "print('\\n'.join(lines), file=sys.stderr); sys.exit(1 if lines else 0)\n")
    _FAKE_SLEEP = "import time; time.sleep(5)\n"

    def _gate_tree(self, td):
        root = Path(td)
        (root / "09-tools").mkdir()
        (root / "09-tools" / "gen.py").write_text(self._FAKE_GEN, encoding="utf-8")
        (root / "09-tools" / "tree.py").write_text(self._FAKE_TREE, encoding="utf-8")
        (root / "09-tools" / "sleepy.py").write_text(self._FAKE_SLEEP, encoding="utf-8")
        steps = {"gen.py --check": ("gen.py", ["--check"]), "tree.py": ("tree.py", []), "sleepy.py": ("sleepy.py", [])}
        classes = {"skills": {"globs": ["03-skills/**"], "owns": ["gen.py --check"], "tree": ["tree.py"]},
                   "markdown": {"globs": ["**/*.md"], "owns": [], "tree": ["tree.py"]},
                   "slow": {"globs": ["slow/**"], "owns": [], "tree": ["sleepy.py"]}}
        return root, steps, classes

    def _git(self, root, *args, env=None):
        e = dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="Pat Sample",
                 GIT_AUTHOR_EMAIL="pat@example.invalid", GIT_COMMITTER_NAME="Pat Sample",
                 GIT_COMMITTER_EMAIL="pat@example.invalid", **(env or {}))
        r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, env=e, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def test_h10_cursor_replay_stale_registry_is_charged(self):
        # (a) a SKILL.md edit with a stale registry exits 1, charged to skills via its own generator.
        d = load("close-out-dispatch")
        with tempfile.TemporaryDirectory() as td:
            root, steps, classes = self._gate_tree(td)
            (root / "stale").write_text("1", encoding="utf-8")
            res = d.run_gate({"changed": ["03-skills/x/SKILL.md"]}, root=root, classes=classes, steps=steps)
            gen = next(r for r in res["results"] if r["step"] == "gen.py --check")
            self.assertEqual((res["rc"], gen["status"]), (1, "CHARGED"), res)
            self.assertIn("owned by class skills", gen["why"])

    def test_h10_docs_only_diff_runs_only_markdown_steps(self):
        # (b) on the live table: a docs-only diff selects no owned generator and no tool self-test.
        d = load("close-out-dispatch")
        sel = d.select_steps(["01-frameworks/06-qa-operating-model.md"])
        self.assertEqual(sel["classes"], ["markdown", "all"])
        allowed = set(d.DIFF_CLASSES["markdown"]["tree"]) | set(d.DIFF_CLASSES["all"]["tree"])
        self.assertTrue(sel["steps"] and all(n in allowed and o is None for n, o in sel["steps"]), sel)

    def test_h10_filter_and_plugin_gaps_fail_check(self):
        # (c) a filter gap and a plugin path outside surface-config FAIL --check on the live table.
        d = load("close-out-dispatch")
        self.assertEqual(d.check_diff_classes(), [])
        wfs = d.read_workflows(d.ROOT)
        cut = {}
        for name, w in wfs.items():
            w = dict(w)
            if w.get("push"):
                w["push"] = [f for f in w["push"] if f not in (".claude/**", ".claude/hooks/**")]
            cut[name] = w
        errs = d.check_diff_classes(workflows=cut)
        self.assertTrue(any("filter gap" in e and ".claude/hooks/**" in e for e in errs), errs)
        sc = dict(d.DIFF_CLASSES["surface-config"])
        sc["globs"] = [g for g in sc["globs"] if g not in (".claude/skills/**", "00-bootstrap/dist/**")]
        errs = d.check_diff_classes(classes=dict(d.DIFF_CLASSES, **{"surface-config": sc}))
        self.assertTrue(any(e.startswith("plugin path ") for e in errs), errs)
        self.assertTrue(any("00-bootstrap/dist/plugin-hooks.json" in e for e in errs), errs)
        gate = dict(wfs[d.GATE_WORKFLOW], schedule=False)
        errs = d.check_diff_classes(workflows=dict(wfs, **{d.GATE_WORKFLOW: gate}))
        self.assertTrue(any("schedule" in e for e in errs), errs)

    def test_h10_invented_step_fails_check(self):
        # (d) a class naming build-registry.py --self-test (not in QUALITY_CHAIN) FAILs --check.
        d = load("close-out-dispatch")
        sk = dict(d.DIFF_CLASSES["skills"], owns=list(d.DIFF_CLASSES["skills"]["owns"]) + ["build-registry.py --self-test"])
        errs = d.check_diff_classes(classes=dict(d.DIFF_CLASSES, skills=sk))
        self.assertTrue(any("build-registry.py --self-test" in e and "QUALITY_CHAIN" in e for e in errs), errs)

    def test_h10_sleeping_step_is_skipped_exit_2(self):
        # (e)
        d = load("close-out-dispatch")
        with tempfile.TemporaryDirectory() as td:
            root, steps, classes = self._gate_tree(td)
            res = d.run_gate({"changed": ["slow/x"]}, root=root, classes=classes, steps=steps, step_timeout=0.5)
            self.assertEqual(res["rc"], 2, res)
            self.assertEqual(res["results"][0]["status"], "SKIPPED")

    def test_h10_error_outside_the_diff_is_ambient(self):
        # (f) an integrity error on an untracked file outside the diff is AMBIENT: printed, exit 0.
        d = load("close-out-dispatch")
        with tempfile.TemporaryDirectory() as td:
            root, steps, classes = self._gate_tree(td)
            (root / "errors.txt").write_text("scratch/untracked-note.md: dangling link\n", encoding="utf-8")
            res = d.run_gate({"changed": ["docs/a.md"]}, root=root, classes=classes, steps=steps)
            self.assertEqual((res["rc"], res["results"][0]["status"]), (0, "AMBIENT"), res)
            self.assertIn("AMBIENT", d.format_gate(res))

    def test_h10_deleted_note_linked_from_unchanged_file_is_charged(self):
        # (g) whole-tree validators name the file CONTAINING the dangling link; the deleted stem charges it.
        d = load("close-out-dispatch")
        with tempfile.TemporaryDirectory() as td:
            root, steps, classes = self._gate_tree(td)
            (root / "errors.txt").write_text("docs/unchanged.md: dangling wikilink [[gone-note]]\n", encoding="utf-8")
            res = d.run_gate({"changed": [], "deleted": ["docs/gone-note.md"]}, root=root, classes=classes, steps=steps)
            self.assertEqual((res["rc"], res["results"][0]["status"]), (1, "CHARGED"), res)

    def test_h10_touch_list_leaves_other_sessions_paths_ambient(self):
        # (h) with a touch-list, an error on another session's path is AMBIENT even though it is in the diff.
        d = load("close-out-dispatch")
        with tempfile.TemporaryDirectory() as td:
            root, steps, classes = self._gate_tree(td)
            (root / "errors.txt").write_text("docs/theirs.md: smell\n", encoding="utf-8")
            paths = {"changed": ["docs/mine.md", "docs/theirs.md"]}
            res = d.run_gate(paths, root=root, classes=classes, steps=steps, touched=["docs/mine.md"])
            self.assertEqual((res["rc"], res["results"][0]["status"]), (0, "AMBIENT"), res)
            res = d.run_gate(paths, root=root, classes=classes, steps=steps)
            self.assertEqual(res["rc"], 1, res)

    def test_h10_new_project_folder_is_classed(self):
        # (i)
        d = load("close-out-dispatch")
        tracked = d._tracked(d.ROOT) + ["07-projects/99-new/notes.txt", "07-projects/99-new/PROJECT.md"]
        self.assertEqual([e for e in d.check_diff_classes(tracked=tracked) if "99-new" in e], [])

    def test_h10_baseline_charges_only_new_errors(self):
        d = load("close-out-dispatch")
        with tempfile.TemporaryDirectory() as td:
            root, steps, classes = self._gate_tree(td)
            self._git(root, "init", "-q", "-b", "main")
            (root / "errors.txt").write_text("docs/old.md: known smell\n", encoding="utf-8")
            self._git(root, "add", "-A")
            self._git(root, "commit", "-q", "-m", "base")
            base = self._git(root, "rev-parse", "HEAD")
            res = d.run_gate({"changed": ["docs/old.md"]}, root=root, classes=classes, steps=steps, baseline=base)
            self.assertEqual((res["rc"], res["results"][0]["status"]), (0, "AMBIENT"), res)
            (root / "errors.txt").write_text("docs/old.md: known smell\ndocs/else.md: new smell\n", encoding="utf-8")
            res = d.run_gate({"changed": ["docs/x.md"]}, root=root, classes=classes, steps=steps, baseline=base)
            self.assertEqual((res["rc"], res["results"][0]["status"]), (1, "CHARGED"), res)

    def test_h10_receipt_trailer_join_three_surfaces(self):
        # Receipts x trailers over a synthetic repo: Claude Code gated, Cursor ungated, Codex laned with its
        # transcript column an honest SKIP; the unlaned count covers the one untrailered commit.
        d = load("close-out-dispatch")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._git(root, "init", "-q", "-b", "main")
            self._git(root, "commit", "-q", "--allow-empty", "-m", "base")
            heads = {}
            for lane in ("claude-code/claude/dev-a", "cursor/cursor/dev-a", "codex/codex/dev-b", None):
                parent = self._git(root, "rev-parse", "HEAD")
                extra = ["--trailer", f"{d.TRAILER_KEY}: {lane}"] if lane else []
                self._git(root, "commit", "-q", "--allow-empty", "-m", f"work {lane}", *extra)
                heads[lane] = parent
            receipts = [d.make_receipt({"surface": "claude-code", "family": "claude", "device": "dev-a",
                                        "repo_slug": "pat-sample/ws"}, via="t", head=heads["claude-code/claude/dev-a"],
                                       classes=["markdown"], verdict={"result": "pass"}),
                        d.make_receipt({"surface": "cursor", "family": "cursor", "device": "dev-a",
                                        "repo_slug": "pat-sample/ws"}, via="t", head="0" * 40, classes=["tools"],
                                       verdict={"result": "pass"})]
            commits = d.read_commits(root, "HEAD~4..HEAD")
            res = d.compliance(receipts, commits)
            rows = {r["surface"]: r for r in res["rows"]}
            self.assertEqual((rows["claude-code"]["commits"], rows["claude-code"]["gated"]), (1, 1), rows)
            self.assertEqual((rows["cursor"]["commits"], rows["cursor"]["gated"], rows["cursor"]["receipts"]), (1, 0, 1))
            self.assertEqual(rows["codex"]["commits"], 1)
            self.assertTrue(rows["codex"]["transcripts"].startswith("SKIP"))
            self.assertEqual(res["unlaned"], 1)
            out = d.format_compliance(res, "HEAD~4..HEAD")
            self.assertIn("codex", out)
            self.assertIn("transcripts=SKIP", out)
            for secret_shape in ("@", "/Users/", "http"):
                self.assertNotIn(secret_shape, json.dumps(receipts))

    def test_h10_unlaned_count_on_a_synthetic_range(self):
        d = load("close-out-dispatch")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._git(root, "init", "-q", "-b", "main")
            self._git(root, "commit", "-q", "--allow-empty", "-m", "old")
            start = self._git(root, "rev-parse", "HEAD")
            for i, lane in enumerate(["cursor/cursor/dev-a", None, None, "claude-code/claude/dev-a", "bad-value"]):
                extra = ["--trailer", f"{d.TRAILER_KEY}: {lane}"] if lane else []
                self._git(root, "commit", "-q", "--allow-empty", "-m", f"c{i}", *extra)
            self.assertEqual(d.unlaned(d.read_commits(root, f"{start}..HEAD")), 3)

    def test_h10_card_ci_read_against_a_stub_server(self):
        # Offline-safe: a local stub stands in for api.github.com; the request must carry no credential even
        # with a token in the environment. A sandbox that denies local binding SKIPs (never a pass).
        import http.server
        import threading
        ss = load("session-status")
        seen = []

        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                seen.append((self.path, {k.lower(): v for k, v in self.headers.items()}))
                body = json.dumps({"total_count": 2, "check_runs": [
                    {"name": "gate-selection", "status": "completed", "conclusion": "failure"},
                    {"name": "check", "status": "completed", "conclusion": "success"}]}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *_a):
                pass

        try:
            srv = http.server.HTTPServer(("127.0.0.1", 0), H)
        except OSError as exc:
            self.skipTest(f"local binding denied here ({exc}); run outside the sandbox")
        th = threading.Thread(target=srv.serve_forever, daemon=True)
        th.start()
        saved = {k: os.environ.get(k) for k in ("GITHUB_TOKEN", "GH_TOKEN")}
        os.environ["GITHUB_TOKEN"] = os.environ["GH_TOKEN"] = "fixture-not-a-token"
        try:
            base = f"http://127.0.0.1:{srv.server_address[1]}"
            data = ss.fetch_check_runs("pat-sample/ws", base=base, opener=urllib_opener_no_proxy())
            self.assertEqual(ss.ci_conclusion(data), "failure (gate-selection)")
            self.assertEqual(seen[0][0], "/repos/pat-sample/ws/commits/main/check-runs?per_page=100")
            self.assertNotIn("authorization", seen[0][1])
            srv.shutdown()
            srv.server_close()
            t0 = __import__("time").monotonic()
            self.assertIsNone(ss.fetch_check_runs("pat-sample/ws", base=base, timeout=1.0, opener=urllib_opener_no_proxy()))
            self.assertLess(__import__("time").monotonic() - t0, 3.5)
        finally:
            for k, v in saved.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v

    def test_h10_constants_agree(self):
        d = load("close-out-dispatch")
        ss = load("session-status")
        gl = load("git_lanes")
        self.assertEqual(d.TRAILER_KEY, ss.TRAILER_KEY)
        self.assertEqual(d.TRAILER_KEY, gl.TRAILER_KEY)
        self.assertEqual(d.UNLANED_SINCE, ss.UNLANED_SINCE)
        self.assertIn("close-out-dispatch.py --from-diff", (ROOT_DIR / d.GATE_WORKFLOW).read_text(encoding="utf-8"))

    def test_h10_trailer_lane_never_writes_in_an_employer_repo(self):
        # In-process over the fixture tables: an acme-corp (employer) repo gets write=False and the message
        # file stays byte-identical; the pat-sample workspace-role repo gets a trailer.
        import io
        import shutil
        gl = load("git_lanes")
        pr_mod = load("profile_resolve")
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(os.path.realpath(td))
            home = tmp / "home"
            home.mkdir()
            lib = tmp / "lib"
            src = {"devices": TOOLS / "fixtures/identity/devices.json",
                   "context-remotes": TOOLS / "fixtures/identity/context-remotes.json",
                   "surfaces": TOOLS / "fixtures/profile_resolve/surfaces.json",
                   "action-policy": TOOLS / "fixtures/action_policy/action-policy.json",
                   "vetted-scripts": TOOLS / "fixtures/action_policy/vetted-scripts.json"}
            for name, path in src.items():
                dst = lib / pr_mod.TABLE_PATHS[name]
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, dst)
            env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(home), "GIT_CONFIG_NOSYSTEM": "1",
                   "GIT_CONFIG_GLOBAL": "/dev/null", "CURSOR_AGENT": "1"}
            repos = {}
            for slug in ("acme-corp/widget", "pat-sample/ws"):
                r = tmp / slug.replace("/", "-")
                r.mkdir()
                self._git(r, "init", "-q", "-b", "main")
                self._git(r, "remote", "add", "origin", f"git@github.com:{slug}.git")
                repos[slug] = r
            gl._PR = None
            for slug, want in (("acme-corp/widget", False), ("pat-sample/ws", True)):
                v = gl.trailer_decide([], env=env, ancestry=[], root=lib, home=home, cwd=repos[slug])
                self.assertEqual(v["write"], want, (slug, v))
                msg = repos[slug] / "MSG"
                msg.write_text("subject\n", encoding="utf-8")
                before = sorted(p.name for p in repos[slug].rglob("*"))
                gl.run_trailer([str(msg)], err=io.StringIO(), decide=lambda _a, _v=v: _v)
                body = msg.read_text(encoding="utf-8")
                if want:
                    self.assertIn(f"{gl.TRAILER_KEY}: cursor/cursor/", body)
                else:
                    self.assertEqual(body, "subject\n")
                    self.assertEqual(before, sorted(p.name for p in repos[slug].rglob("*")))
            # A person at a terminal (hooks get no tty on stdin; the controlling terminal is the signal) reads
            # as human; without one the label stays unknown; agent markers still win over the terminal.
            human_env = {k: v for k, v in env.items() if k != "CURSOR_AGENT"}
            term = [{"comm": "git"}, {"comm": "zsh"}, {"comm": "login"}, {"comm": "Terminal"}]
            tty, notty = {"stdin": True, "stdout": True}, {"stdin": False, "stdout": False}
            for e, anc, t, want in ((human_env, term, tty, "human/human/"), (human_env, term, notty, "unknown/unknown/"),
                                    (dict(human_env, CLAUDECODE="1"), term[:-1] + [{"comm": "claude"}], tty,
                                     "claude-code/claude/")):
                v = gl.trailer_decide([], env=e, ancestry=anc, root=lib, home=home, cwd=repos["pat-sample/ws"], isatty=t)
                self.assertTrue(v["write"] and v["value"].startswith(want), (want, v))
            gl._PR = None


class TestBuildRelated(unittest.TestCase):
    """A `## Related` inside a fenced example is not the skill's Related block (2026-11-16)."""

    def test_fenced_related_example_preserved(self):
        br = load("build-related")
        src = ("# X\n\n```markdown\n## Related\n- [example]\n```\n\nBody.\n\n"
               "## Related\n- old\n- peer ↔ [[p]]\n")
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "SKILL.md"
            f.write_text(src, encoding="utf-8")
            out, _ = br.apply_block(f, ["- hub → [[h]]"])
        self.assertIn("## Related\n- [example]\n```", out)
        self.assertTrue(out.rstrip().endswith("## Related\n- hub → [[h]]\n- peer ↔ [[p]]"))


class TestCheckSecrets(unittest.TestCase):
    def test_planted_aws_key_fails(self):
        cs = load("check-secrets")
        planted = "AKIA" + "FAKESECRETTEST99"
        hits = cs.findings_in_text(f"aws_key={planted}\n")
        self.assertTrue(any(name == "aws-access-key" for name, _ in hits), hits)

    def test_clean_prose_passes(self):
        cs = load("check-secrets")
        self.assertEqual(cs.findings_in_text("Use the capability registry URL, not a key.\n"), [])

    def test_scan_planted_tree(self):
        cs = load("check-secrets")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            tools = root / "09-tools"
            tools.mkdir()
            planted = "sk-ant-" + ("a" * 24)
            (tools / "leak.txt").write_text(f"key={planted}\n", encoding="utf-8")
            errors = cs.scan_root(root)
            self.assertTrue(any("anthropic-key" in e for e in errors), errors)


class TestLayer0Schema(unittest.TestCase):
    def test_live_files_pass(self):
        vl = load("validate-layer0-schema")
        errors = vl.check_files()
        self.assertEqual(errors, [], errors)

    def test_missing_utterance_fails(self):
        vl = load("validate-layer0-schema")
        errors: list[str] = []
        vl.check_routing_case({"id": "x"}, "row", errors)
        self.assertTrue(any("utterance" in e for e in errors), errors)

    def test_malformed_jsonl_fails(self):
        vl = load("validate-layer0-schema")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            bad = root / "cases.jsonl"
            bad.write_text("{not json\n", encoding="utf-8")
            tr = root / "tr.json"
            tr.write_text(
                '{"spec_version":"1.0","templates":{"A":"x"},"routes":{"a":"b"}}\n',
                encoding="utf-8",
            )
            kh = root / "kh.json"
            kh.write_text('{"spec_version":"1.0","hints":{"a":"b"}}\n', encoding="utf-8")
            errors = vl.check_files(tr, kh, bad)
            self.assertTrue(errors, errors)


class TestScopedCommit(unittest.TestCase):
    """The scoped-commit path must see Bash writes and must not take another session's."""

    def _dispatcher(self):
        # The dispatcher sys.exit(0)s at import without CLAUDE_PROJECT_DIR — that guard
        # is deliberate (a stray copy must not treat an arbitrary cwd as the workspace),
        # so satisfy it rather than working around it.
        path = ROOT_DIR / ".claude" / "hooks" / "dispatcher.py"
        if not path.is_file():
            self.skipTest("dispatcher not present")
        spec = importlib.util.spec_from_file_location("ws_dispatcher", path)
        if spec is None or spec.loader is None:
            self.skipTest("dispatcher not importable")
        mod = importlib.util.module_from_spec(spec)
        prior = os.environ.get("CLAUDE_PROJECT_DIR")
        os.environ["CLAUDE_PROJECT_DIR"] = str(ROOT_DIR)
        try:
            spec.loader.exec_module(mod)
        except SystemExit:  # pragma: no cover - guard tripped anyway
            self.skipTest("dispatcher aborted at import")
        finally:
            if prior is None:
                os.environ.pop("CLAUDE_PROJECT_DIR", None)
            else:
                os.environ["CLAUDE_PROJECT_DIR"] = prior
        return mod

    def test_other_session_claims_are_excluded(self):
        d = self._dispatcher()
        with tempfile.TemporaryDirectory() as td:
            sessions = Path(td)
            original = d.SESSIONS_DIR
            d.SESSIONS_DIR = sessions
            try:
                (sessions / "mine.touched").write_text("a.md\nshared.md\n", encoding="utf-8")
                (sessions / "theirs.touched").write_text("shared.md\nb.md\n", encoding="utf-8")
                claims = d._other_session_claims("mine")
                self.assertEqual(claims, {"shared.md", "b.md"})
                self.assertNotIn("a.md", claims)
                # and a session does not claim against itself
                self.assertEqual(d._other_session_claims("theirs"), {"a.md", "shared.md"})
            finally:
                d.SESSIONS_DIR = original

    def test_bash_writes_are_recorded_by_snapshot_diff(self):
        d = self._dispatcher()
        with tempfile.TemporaryDirectory() as td:
            sessions = Path(td)
            original_dir, original_dirty = d.SESSIONS_DIR, d._dirty_paths
            d.SESSIONS_DIR = sessions
            try:
                # Turn 1: two paths dirty. Neither came through an Edit/Write tool.
                d._dirty_paths = lambda: {"09-tools/x.py", "notes/y.md"}
                d._record_bash_writes("s1")
                touched = (sessions / "s1.touched").read_text(encoding="utf-8").split()
                self.assertIn("09-tools/x.py", touched)
                self.assertIn("notes/y.md", touched)
                # Turn 2: one new path. Only the new one is appended, no duplicates.
                d._dirty_paths = lambda: {"09-tools/x.py", "notes/y.md", "notes/z.md"}
                d._record_bash_writes("s1")
                touched = (sessions / "s1.touched").read_text(encoding="utf-8").split()
                self.assertIn("notes/z.md", touched)
                self.assertEqual(len(touched), len(set(touched)), "no duplicate entries")
                self.assertEqual(touched.count("09-tools/x.py"), 1)
            finally:
                d.SESSIONS_DIR, d._dirty_paths = original_dir, original_dirty

    def test_dirty_paths_parses_rename_and_untracked(self):
        d = self._dispatcher()
        original = d.git
        try:
            d.git = lambda *a, **k: type("R", (), {"stdout": ' M a.md\n?? b.md\nR  old.md -> new.md\n'})()
            self.assertEqual(d._dirty_paths(), {"a.md", "b.md", "new.md"})
        finally:
            d.git = original


class TestSessionStatus(unittest.TestCase):
    def test_check_and_card(self):
        ss = load("session-status")
        data = ss.collect(surface="test", via="test")
        self.assertGreaterEqual(data["pending"], 0)
        self.assertTrue(data["sha"])
        card = ss.format_card(data)
        self.assertIn("workspace: LOADED", card)
        self.assertIn("Active projects", card)
        self.assertIn("Pending:", card)
        self.assertIn("What's on the agenda today?", card)

    def test_pending_counts_open_boxes(self):
        ss = load("session-status")
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "pc.md"
            path.write_text("- [ ] open one\n- [x] done\n- [ ] open two\n", encoding="utf-8")
            self.assertEqual(ss.count_pending(path), 2)

    def test_stamp_age_parses_heading_and_yaml(self):
        # Dates are computed relative to today, never hardcoded: a fixture stamped
        # with the authoring date turns green-on-write into a fail-forever clock bomb
        # (observed 2026-09-15, this very test). Assert the parser, not the calendar.
        ss = load("session-status")
        today = dt.date.today()
        with tempfile.TemporaryDirectory() as td:
            heading = Path(td) / "audit.md"
            heading.write_text(
                f"## {today - dt.timedelta(days=13)} — Personal MacBook Pro\n", encoding="utf-8"
            )
            yaml = Path(td) / "stamp"
            yaml.write_text(
                f"date: {today - dt.timedelta(days=3)}\nreport: x.md\n", encoding="utf-8"
            )
            self.assertEqual(ss._stamp_age_days(heading), 13)
            self.assertEqual(ss._stamp_age_days(yaml), 3)

    # --- appended to TestSessionStatus (H25) ---
    def test_self_test_oracle_and_family_cases(self):
        import contextlib
        import io
        ss = load("session-status")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            rc = ss.self_test()
        if rc == 3:
            self.skipTest("the 2ff02e7 card oracle is not in local history (shallow clone)")
        self.assertEqual(rc, 0)

    def test_no_hostname_map_literal(self):
        src = (TOOLS / "session-status.py").read_text(encoding="utf-8")
        self.assertNotIn("HOSTNAME" + "_MAP", src)

    def test_cursor_sessionstart_renders_the_cursor_card(self):
        """T10 rerun L-01: Cursor exports CLAUDE_PROJECT_DIR into every hook process, which detection
        ranks as Claude. The Cursor shim still renders the Cursor card (no Claude-only hiding)."""
        script = ROOT_DIR / "00-bootstrap" / "dist" / "cursor-sessionstart.sh"
        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            (home / ".claude").mkdir()
            (home / ".claude" / "workspace-brain-path").write_text(f"{ROOT_DIR}\n", encoding="utf-8")
            env = {"HOME": str(home), "PATH": os.environ.get("PATH", "/usr/bin:/bin"), "CURSOR_VERSION": "2.0",
                   "CURSOR_PROJECT_DIR": str(ROOT_DIR), "CLAUDE_PROJECT_DIR": str(ROOT_DIR)}
            r = subprocess.run(["bash", str(script)], input='{"cursor_version": "2.0"}', env=env,
                               capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr)
        ctx = json.loads(r.stdout)["additional_context"]
        self.assertIn("workspace: LOADED", ctx)
        self.assertNotIn("employer projects — handled by", ctx)  # Cursor gets the full card

    def test_import_failure_label_is_short_hostname(self):
        import socket
        ss = load("session-status")
        saved = sys.modules.get("profile_resolve")
        sys.modules["profile_resolve"] = None
        try:
            self.assertEqual(ss.machine_label(), socket.gethostname().split(".", 1)[0])
        finally:
            if saved is None:
                sys.modules.pop("profile_resolve", None)
            else:
                sys.modules["profile_resolve"] = saved


class TestSetupTemplates(unittest.TestCase):
    """T10 rerun L-03: the setup gitconfig template never routes the personal identity over the projects
    root of a device whose default identity is an employer one (employer checkouts live there: I1)."""

    def test_gitconfig_template_has_no_personal_route_over_an_employer_projects_root(self):
        import re
        tpl = (ROOT_DIR / "00-bootstrap" / "setup" / "gitconfig.template").read_text(encoding="utf-8")
        routes = re.findall(r'\[includeIf "gitdir(?:/i)?:([^"]+)"\]\s*\n\s*path\s*=\s*(\S+)', tpl)
        self.assertTrue(routes)
        dev = json.loads((ROOT_DIR / "02-shared-references" / "devices.json").read_text(encoding="utf-8"))
        ids = {i["id"]: i for i in dev["identities"]}
        roots = {d["projects_root"] for d in dev["devices"]
                 if ids.get(d.get("default_identity"), {}).get("class") == "employer"}
        self.assertTrue(roots)
        for pat, path in routes:
            if "personal" not in path:
                continue
            for r in roots:
                with self.subTest(route=pat, projects_root=r):
                    self.assertFalse(f"~/{r}/".casefold().startswith(pat.rstrip("*").casefold()),
                                     f"{pat} -> {path} covers ~/{r}/")


class TestPublicClaims(unittest.TestCase):
    """T10 rerun L-04: a public gate description never claims a parity the registrations do not deliver."""

    def test_surface_parity_claim_matches_the_cursor_registrations(self):
        regs = ""
        for rel in ("00-bootstrap/dist/cursor-hooks.json", ".cursor/hooks.json"):
            p = ROOT_DIR / rel
            if p.is_file():
                regs += p.read_text(encoding="utf-8")
        if "cursor-prompt-route" in regs or "beforeSubmitPrompt" in regs:
            self.skipTest("a Cursor prompt-route registration exists again; the parity claim may stand")
        agents = " ".join((ROOT_DIR / "AGENTS.md").read_text(encoding="utf-8").split())
        self.assertNotIn("every surface delivers the SAME context", agents)


class TestShadcnLintOverlay(unittest.TestCase):
    def _probe(self):
        path = TOOLS / "shadcn-lint" / "probe.py"
        spec = importlib.util.spec_from_file_location("shadcn_lint_probe", path)
        if spec is None or spec.loader is None:
            raise RuntimeError(f"cannot load {path}")
        mod = importlib.util.module_from_spec(spec)
        sys.modules["shadcn_lint_probe"] = mod
        spec.loader.exec_module(mod)
        return mod

    def test_overlay_self_test_passes(self):
        probe = self._probe()
        self.assertEqual(probe.self_test(), [])

    def test_overlay_rejects_radix_step_and_allows_semantic(self):
        probe = self._probe()
        spec = probe.load_spec()
        self.assertEqual(probe.iter_leaks("bg-primary mt-4", spec), [])
        self.assertEqual(probe.iter_leaks("bg-blue-9", spec), ["bg-blue-9"])
        self.assertEqual(probe.iter_leaks("md:bg-blue-500/50", spec), ["md:bg-blue-500/50"])
        self.assertEqual(probe.iter_leaks("bg-white", spec), ["bg-white"])
        self.assertEqual(probe.iter_leaks("bg-cds-blue-500", spec), ["bg-cds-blue-500"])
        self.assertEqual(probe.iter_leaks("bg-cds-gray-1000", spec), ["bg-cds-gray-1000"])

    def test_overlay_policy_names_shadcn_rules(self):
        probe = self._probe()
        self.assertEqual(probe.validate_policy(), [])
        self.assertEqual(probe.validate_config(), [])

    def test_overlay_refuses_policy_that_disables_raw_colors(self):
        probe = self._probe()
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "design-system.lint.json"
            rules = {name: "error" for name in probe.REQUIRED_SHADCN_RULES}
            path.write_text(
                json.dumps(
                    {
                        "rules": rules,
                        "overrides": [
                            {
                                "files": ["**/components/ui/**"],
                                "rules": {"shadcn/no-raw-colors": "off"},
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            errors = probe.validate_policy(path)
            self.assertTrue(any("no-raw-colors" in e for e in errors), errors)

    def test_overlay_refuses_tuple_off_and_warn(self):
        probe = self._probe()
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "design-system.lint.json"
            rules = {name: "error" for name in probe.REQUIRED_SHADCN_RULES}
            path.write_text(
                json.dumps(
                    {
                        "rules": {
                            **rules,
                            "shadcn/no-raw-colors": ["off", {"message": "x"}],
                        },
                        "overrides": [{"files": ["**/*"], "rules": {}}],
                    }
                ),
                encoding="utf-8",
            )
            errors = probe.validate_policy(path)
            self.assertTrue(any("no-raw-colors" in e for e in errors), errors)
            path.write_text(
                json.dumps(
                    {
                        "rules": rules,
                        "overrides": [
                            {
                                "files": ["**/components/ui/**"],
                                "rules": {"ds-lint/no-tier-leakage": "warn"},
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            errors = probe.validate_policy(path)
            self.assertTrue(any("no-tier-leakage" in e for e in errors), errors)

    def test_overlay_refuses_config_without_companion_rule(self):
        probe = self._probe()
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "eslint.ds.config.mjs"
            path.write_text("export default []\n", encoding="utf-8")
            errors = probe.validate_config(path)
            self.assertTrue(any("no-tier-leakage" in e for e in errors), errors)


class TestProfileResolve(unittest.TestCase):
    """H2 resolver: fixtures, shipped tables, detection seams, scan refusal (profile_resolve.py)."""

    @classmethod
    def setUpClass(cls):
        cls.mod = load("profile_resolve")

    def test_self_test_negative_fixtures(self):
        rc = self.mod.self_test()
        if rc == 3:
            self.skipTest("profile_resolve self-test SKIPPED cases (git below 2.54, ps not permitted, or a pinned copy)")
        self.assertEqual(rc, 0)

    def test_shipped_tables_validate(self):
        res = self.mod.validate_tables()["tables"]
        for name in ("devices", "context-remotes"):
            self.assertTrue(res[name]["present"], name)
            self.assertTrue(res[name]["ok"], res[name]["errors"])
        for name, entry in res.items():
            if entry["present"]:
                self.assertTrue(entry["ok"], f"{name}: {entry['errors']}")

    def test_hostname_normalization(self):
        for row in self.mod.load_table("devices").get("devices") or []:
            h0 = (row.get("hostnames") or [None])[0]
            if not h0:
                continue
            for host in (h0 + ".lan", h0.lower(), h0.upper() + ".local"):
                self.assertEqual(self.mod.current_device(hostname=host)["id"], row["id"])
        dev = self.mod.current_device(hostname="host-z.local", scutil=lambda: None)
        self.assertEqual(dev["id"], "unknown")
        self.assertFalse(dev["hostname_known"])
        self.assertTrue(dev["notice"])

    def test_normalize_remote_drops_userinfo(self):
        fake = "not-a-real-" + "credential"
        n = self.mod.normalize_remote(f"https://someone:{fake}@bitbucket.org/Acme-BB/x.git")
        self.assertEqual((n["host"], n["owner"], n["slug"], n["form"]),
                         ("bitbucket.org", "acme-bb", "acme-bb/x", "https-userinfo"))
        self.assertNotIn(fake, json.dumps(n))
        self.assertEqual(self.mod.normalize_remote("github-work:acme-corp/x")["host"], "github.com")

    def test_scan_refused_under_claude_env_cache_untouched(self):
        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            tel = self.mod.ws_paths(home=home)["telemetry"]
            tel.mkdir(parents=True)
            cache = tel / "checkouts.json"
            cache.write_text('{"schema_version": 1, "checkouts": []}\n', encoding="utf-8")
            before = cache.read_bytes()
            det = self.mod.detect_surface(env={"CLAUDE_PROJECT_DIR": "/x"}, ancestry=[{"comm": "launchd"}],
                                          isatty={"stdin": False, "stdout": False})
            out = self.mod.scan(home=home, detection=det)
            self.assertTrue(out["refused"])
            self.assertEqual(cache.read_bytes(), before)

    def test_agent_check_seams(self):
        tty = {"stdin": True, "stdout": True}
        shell = [{"comm": "zsh"}, {"comm": "Terminal"}, {"comm": "launchd"}]
        self.assertTrue(self.mod.agent_check(env={}, ancestry=shell, isatty=tty)["human"])
        self.assertFalse(self.mod.agent_check(env={"CI": "1"}, ancestry=shell, isatty=tty)["human"])
        self.assertFalse(self.mod.agent_check(env={"CLAUDECODE": "1"}, ancestry=shell, isatty=tty)["human"])
        r = self.mod.agent_check(env={}, ancestry=[{"comm": "zsh"}, {"comm": "Claude Helper (Renderer)"}], isatty=tty)
        self.assertFalse(r["human"])
        self.assertIn("agent:claude", r["reasons"])

    def test_workspace_classifies_personal(self):
        res = self.mod.repo_resolve(str(ROOT_DIR), detection=self.mod.detect_surface(
            env={}, ancestry=[{"comm": "claude"}], isatty={"stdin": False, "stdout": False}))
        self.assertIn(res["source"], ("workspace-root", "linked-worktree"))
        self.assertEqual(self.mod.classify_word(res), "personal")

    # ---- W3-3: the device-local owner overlay (fixture folder names only; real ones never enter the repo)

    SHELL = [{"comm": "zsh"}, {"comm": "Terminal"}, {"comm": "launchd"}]
    TTY = {"stdin": True, "stdout": True}

    def _overlay_world(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        tmp = Path(os.path.realpath(td.name))
        root = self.mod._fixture_root(tmp)
        home = tmp / "home-a"
        projects = home / "Projects"
        self.mod.ws_paths(home=home)["control"].mkdir(parents=True)
        w = self.mod._write
        w(projects / "loose-work" / "a.txt", "x\n")
        w(projects / "loose-own" / "sub" / "b.txt", "x\n")
        self.mod._fake_repo(projects / "loose-own" / "own-repo", {"origin": "https://github.com/pat-sample/own.git"})
        w(projects / "loose-mixed" / "c.txt", "x\n")
        self.mod._fake_repo(projects / "loose-mixed" / "job", {"origin": "https://github.com/acme-corp/job.git"})
        w(projects / "loose-globbed" / "acme-sub" / "d.txt", "x\n")
        w(projects / "acme-notes" / "e.txt", "x\n")
        human = self.mod.detect_surface(env={}, ancestry=self.SHELL, isatty=self.TTY)
        claude = self.mod.detect_surface(env={"CLAUDECODE": "1"}, ancestry=[{"comm": "claude"}],
                                         isatty={"stdin": False, "stdout": False})
        return root, home, projects, human, claude

    def _write_overlay(self, home, device, folders):
        self.mod._write(self.mod.owner_overlay_path(home=home),
                        json.dumps({"schema_version": 1, "device": device, "folders": folders}))

    def _res(self, root, home, path, det, host="host-a", cache=None):
        return self.mod.repo_resolve(str(path), root=root, home=home, detection=det, hostname=host,
                                     cache=cache if cache is not None else {"checkouts": []})

    def test_owner_overlay_employer_tightens(self):
        root, home, projects, human, claude = self._overlay_world()
        target = projects / "loose-work" / "a.txt"
        self.assertEqual(self.mod.classify_word(self._res(root, home, target, human)), "unknown")
        self._write_overlay(home, "dev-b", {"loose-work": "employer"})   # tighten ignores the device
        for det in (human, claude):
            r = self._res(root, home, target, det)
            self.assertEqual((r["owner_class"], r["source"], r["positively_personal"]),
                             ("employer", "owner-overlay", False))
        # a personal repo inside a declared work folder: most restrictive wins, with a conflict
        self.mod._fake_repo(projects / "loose-work" / "mine", {"origin": "https://github.com/pat-sample/m.git"})
        r = self._res(root, home, projects / "loose-work" / "mine", human)
        self.assertEqual(r["owner_class"], "employer")
        self.assertTrue(r["conflict"])
        self.assertNotIn("loose-work", json.dumps(r["reasons"]), "reasons never name a folder")

    def test_owner_overlay_personal_loosens_only_non_git(self):
        root, home, projects, human, claude = self._overlay_world()
        self._write_overlay(home, "dev-a", {"loose-own": "personal"})
        r = self._res(root, home, projects / "loose-own" / "sub" / "b.txt", human)
        self.assertTrue(r["positively_personal"], r["reasons"])
        self.assertEqual(self.mod.classify_word(r), "personal")
        # inside the repo beneath: its remotes decide, the overlay does not
        r = self._res(root, home, projects / "loose-own" / "own-repo", human)
        self.assertEqual(r["source"], "live")
        self.assertIsNone(r["owner_overlay"]["effect"])
        # an agent chain never opens the repo beneath: without a cache row the loosen is refused ...
        r = self._res(root, home, projects / "loose-own" / "sub", claude)
        self.assertEqual(self.mod.classify_word(r), "unknown")
        self.assertIn("checkout cache", r["owner_overlay"]["reason"])
        # ... and with a personal cache row it applies
        cache = {"checkouts": [{"path": str(projects / "loose-own" / "own-repo"), "owner_class": "personal",
                                "remotes": []}]}
        r = self._res(root, home, projects / "loose-own" / "sub", claude, cache=cache)
        self.assertEqual(self.mod.classify_word(r), "personal", r["reasons"])

    def test_owner_overlay_personal_refused(self):
        root, home, projects, human, claude = self._overlay_world()
        self._write_overlay(home, "dev-a", {"loose-mixed": "personal", "loose-globbed": "personal",
                                            "acme-notes": "personal"})
        cases = {"loose-mixed": (projects / "loose-mixed" / "c.txt", "employer owner"),
                 "loose-globbed": (projects / "loose-globbed", "employer glob"),
                 "acme-notes": (projects / "acme-notes" / "e.txt", "employer glob")}
        for name, (path, why) in cases.items():
            with self.subTest(folder=name):
                r = self._res(root, home, path, human)
                self.assertFalse(r["positively_personal"])
                self.assertIn(why, r["owner_overlay"]["reason"])
        # an employer checkout beneath, known only from the cache, also refuses
        self._write_overlay(home, "dev-a", {"loose-own": "personal"})
        cache = {"checkouts": [{"path": str(projects / "loose-own" / "own-repo"), "owner_class": "employer",
                                "remotes": []}]}
        r = self._res(root, home, projects / "loose-own" / "sub", claude, cache=cache)
        self.assertIn("employer checkout", r["owner_overlay"]["reason"])
        # an employer overlay entry beneath a personal one: most restrictive wins for both
        self._write_overlay(home, "dev-a", {"loose-own": "personal", "loose-own/sub": "employer"})
        r = self._res(root, home, projects / "loose-own" / "sub" / "b.txt", human)
        self.assertEqual(r["owner_class"], "employer")

    def test_owner_overlay_device_mismatch_ignored(self):
        root, home, projects, human, _claude = self._overlay_world()
        self._write_overlay(home, "dev-b", {"loose-own": "personal"})
        r = self._res(root, home, projects / "loose-own" / "sub", human, host="host-a")
        self.assertEqual(self.mod.classify_word(r), "unknown")
        self.assertIn("another device", r["owner_overlay"]["reason"])
        self.assertEqual(self.mod.classify_word(self._res(root, home, projects / "loose-own" / "sub", human,
                                                          host="host-b")), "personal")

    def test_owner_overlay_validation(self):
        v = self.mod.validate_owner_overlay
        self.assertEqual(v({"schema_version": 1, "device": "dev-a", "folders": {"a": "employer", "b/c": "personal"}},
                           device_ids={"dev-a"}), [])
        bad = v({"schema_version": 2, "device": "dev-z", "folders": {"../x": "employer", "/abs": "personal",
                                                                    "y": "work", "A": "employer", "a": "personal"},
                 "extra": 1}, device_ids={"dev-a"})
        for frag in ("schema_version", "device", "'..'", "relative", "must be one of", "duplicates", "unknown key"):
            self.assertTrue(any(frag in e for e in bad), (frag, bad))

    def test_owners_set_is_human_only(self):
        root, home, projects, human, _claude = self._overlay_world()
        path = self.mod.owner_overlay_path(home=home)
        kw = {"root": root, "home": home, "hostname": "host-a"}
        for word in ("work", "personal"):
            r = self.mod.owners_set("loose-work", word, env={"CLAUDECODE": "1"}, ancestry=[{"comm": "claude"}],
                                    isatty={"stdin": False, "stdout": False}, **kw)
            self.assertEqual((r["exit"], r["refused"], r["folders"]), (4, True, None))
            self.assertIn("needs Sean at a terminal", r["reasons"][0])
        r = self.mod.owners_set("loose-work", unset=True, env={"CI": "1"}, ancestry=self.SHELL, isatty=self.TTY, **kw)
        self.assertEqual(r["exit"], 4)
        self.assertFalse(path.exists(), "a refused set wrote the overlay")
        human_kw = dict(kw, env={}, ancestry=self.SHELL, isatty=self.TTY)
        self.assertEqual(self.mod.owners_set("loose-work", "work", **human_kw)["exit"], 0)
        self.assertEqual(self.mod.owners_set(str(projects / "loose-own"), "personal", **human_kw)["exit"], 0)
        r = self.mod.owners_set("loose-mixed", "personal", **human_kw)
        self.assertEqual(r["exit"], 4)
        self.assertIn("personal refused", r["reasons"][0])
        obj = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(obj, {"schema_version": 1, "device": "dev-a",
                               "folders": {"loose-own": "personal", "loose-work": "employer"}})
        if os.name != "nt":  # Windows has no mode bits to check
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.mod.owners_set("loose-work", unset=True, **human_kw)["exit"], 0)
        self.assertEqual(self.mod.owners_set("loose-work", unset=True, **human_kw)["exit"], 3)
        with self.assertRaises(self.mod.OwnersError):
            self.mod.owners_set("../elsewhere", "work", **human_kw)
        # list is any caller; since 2026-10-06 a Claude chain sees employer folder names too
        # (decision-claude-employer-surface)
        self.assertEqual(self.mod.owners_set("loose-work", "work", **human_kw)["exit"], 0)
        det = self.mod.detect_surface(env={"CLAUDECODE": "1"}, ancestry=[{"comm": "claude"}],
                                      isatty={"stdin": False, "stdout": False})
        lst = self.mod.owners_list(root=root, home=home, hostname="host-a", detection=det)
        self.assertIn("loose-work", json.dumps(lst))
        self.assertIn("loose-own", json.dumps(lst))
        # control/ absent: never created
        bare = Path(self._overlay_tmp()) / "bare-home"
        r = self.mod.owners_set("x", "work", root=root, home=bare, hostname="host-a", env={}, ancestry=self.SHELL,
                                isatty=self.TTY)
        self.assertEqual(r["exit"], 3)
        self.assertFalse((bare / ".config").exists())

    def _overlay_tmp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        return td.name

    @unittest.skipUnless(os.environ.get("CI"), "real stub-ancestor chain runs in CI only")
    def test_stub_ancestor_chain(self):
        rc = self.mod.self_test(stub_chain=True)
        git = subprocess.run(["git", "--version"], capture_output=True, text=True, timeout=10).stdout.strip()
        # A SKIP (exit 3) is not a pass; name it: the hook-level floor fixtures need git >= 2.54 (T10 rerun T-04).
        self.assertEqual(rc, 0, f"self_test(stub_chain=True) exit {rc}; skipped {list(self.mod._SELFTEST_SKIPS)}; "
                                f"{git} (the hook-level floor fixtures need git >= 2.54)")


class TestActionPolicy(unittest.TestCase):
    """H22 action policy: committed table schema, decide() matrix, verb map, bypass, routes (profile_resolve.py)."""

    @classmethod
    def setUpClass(cls):
        cls.mod = load("profile_resolve")
        cls.fx = TOOLS / "fixtures" / "action_policy"

    def _tmp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        return Path(os.path.realpath(td.name))

    def test_t7_fixture_suite(self):
        fails = []
        self.mod._t7_self_test(self._tmp(), lambda cond, label: None if cond else fails.append(label))
        self.assertEqual(fails, [])

    def test_committed_tables_validate_and_fixture_mirrors_ids(self):
        res = self.mod.validate_tables()["tables"]
        for name in ("action-policy", "vetted-scripts"):
            self.assertTrue(res[name]["present"], name)
            self.assertTrue(res[name]["ok"], res[name]["errors"])
        real = self.mod.load_table("action-policy")
        fx = json.loads((self.fx / "action-policy.json").read_text(encoding="utf-8"))
        self.assertEqual([r["id"] for r in real["rules"]], [r["id"] for r in fx["rules"]])
        self.assertEqual([r["id"] for r in real["verb_map"]], [r["id"] for r in fx["verb_map"]])

    def test_schema_negatives_fail_the_validator(self):
        base = json.loads((self.fx / "action-policy.json").read_text(encoding="utf-8"))
        cases = [
            (lambda t: t["rules"][2]["when"].__setitem__("action_class", ["mischief"]), "unknown value 'mischief'"),
            (lambda t: t.pop("default_outcome"), "missing key 'default_outcome'"),
            (lambda t: t["rules"][0]["when"].__setitem__("mood", True), "unknown key 'mood'"),
            (lambda t: t["verb_map"][0].__setitem__("class", "mischief"), "unknown class"),
        ]
        for mutate, needle in cases:
            bad = json.loads(json.dumps(base))
            mutate(bad)
            errs = self.mod.validate_table("action-policy", bad)
            self.assertTrue(any(needle in e for e in errs), (needle, errs))

    def test_matrix_matches_item9_oracle(self):
        table = json.loads((self.fx / "action-policy.json").read_text(encoding="utf-8"))
        rows = self.mod._matrix_facts()
        self.assertGreater(len(rows), 10000)
        for f in rows:
            self.assertEqual(self.mod.policy_decide(f, table)["outcome"], self.mod._oracle(f), f)

    def test_committed_rows_p19_p21_p22_p40(self):
        t = self.mod.load_table("action-policy")
        base = {"walls_family": "claude", "device": "work-mbp", "positively_personal": False,
                "under_projects_root": False, "chain_has_agent": True, "hook_bypass": False}
        d = self.mod.policy_decide(dict(base, owner_class="unknown", action_class="author", has_remote=False), t)
        self.assertEqual((d["rule_id"][:3], d["outcome"]), ("P33", "allow"))  # P33 covers Claude since 2026-10-06
        d = self.mod.policy_decide(dict(base, owner_class="third-party", action_class="meta", has_remote=True), t)
        self.assertEqual((d["rule_id"][:3], d["outcome"]), ("P21", "allow"))
        d = self.mod.policy_decide(dict(base, owner_class="third-party", action_class="publish", has_remote=True), t)
        self.assertEqual((d["rule_id"][:3], d["outcome"]), ("P22", "deny"))
        d = self.mod.policy_decide(dict(base, owner_class="employer", action_class="meta", has_remote=True), t)
        self.assertEqual((d["rule_id"][:3], d["outcome"]), ("P32", "allow"))
        d = self.mod.policy_decide(dict(base, owner_class="employer", action_class="content-read", has_remote=True,
                                        device="personal-mbp"), t)
        self.assertEqual((d["rule_id"][:3], d["outcome"]), ("P32", "allow"))  # every declared device since 2026-10-24
        for fam in ("cursor", "claude"):  # 2026-10-24: P40 retired, the Personal MBP meets P31/P32
            d = self.mod.policy_decide({"walls_family": fam, "device": "personal-mbp", "owner_class": "employer",
                                        "action_class": "author", "target_ref": "default", "chain_has_agent": True,
                                        "hook_bypass": False}, t)
            self.assertEqual((d["rule_id"][:3], d["outcome"]), ("P31", "deny"), fam)
            d = self.mod.policy_decide({"walls_family": fam, "device": "personal-mbp", "owner_class": "employer",
                                        "action_class": "author", "target_ref": "non-default", "chain_has_agent": True,
                                        "hook_bypass": False}, t)
            self.assertEqual((d["rule_id"][:3], d["outcome"]), ("P32", "allow"), fam)

    def test_cloud_sessions_follow_each_repo(self):
        """2026-10-23 (decision-remote-sessions-both-contexts): a cloud session does employer work under the
        Work MBP's conduct, keeps personal repos personal, and a marker never relabels a declared machine."""
        t = self.mod.load_table("action-policy")
        base = {"device": "cloud", "positively_personal": False, "under_projects_root": False,
                "chain_has_agent": True, "hook_bypass": False, "has_remote": True}
        for fam in ("claude", "cursor", "codex"):
            for oc, ac, ref, want in (("employer", "author", "non-default", ("P39", "allow")),
                                      ("employer", "publish", "default", ("P38", "deny")),
                                      ("employer", "author", "unknown", ("P38", "deny")),
                                      ("employer", "merge", "non-default", ("P37", "deny"))):
                d = self.mod.policy_decide(dict(base, walls_family=fam, owner_class=oc, action_class=ac,
                                                target_ref=ref), t)
                self.assertEqual((d["rule_id"][:3], d["outcome"]), want, (fam, oc, ac, ref))
        d = self.mod.policy_decide(dict(base, walls_family="claude", owner_class="personal", positively_personal=True,
                                        action_class="publish", target_ref="default"), t)
        self.assertEqual(d["outcome"], "allow")
        d = self.mod.policy_decide(dict(base, walls_family="claude", owner_class="unknown", action_class="publish",
                                        target_ref="non-default"), t)
        self.assertEqual(d["outcome"], "deny")  # an undeclared owner stays denied in the cloud too
        marked = {"CLAUDE_CODE_REMOTE": "true"}
        self.assertEqual(self.mod.current_device(hostname="vm-x", env=marked)["id"], "cloud")
        self.assertEqual(self.mod.current_device(hostname="vm-x", env={"WS_CLOUD_SESSION": "1"})["id"], "cloud")
        self.assertEqual(self.mod.current_device(hostname="vm-x", env={})["id"], "unknown")
        dev = self.mod.load_table("devices")
        for d0 in dev["devices"]:
            h0 = d0["hostnames"][0]
            self.assertEqual(self.mod.current_device(hostname=h0, env=marked)["id"], d0["id"], h0)
        self.assertEqual(self.mod.identity_rule("cursor", "cloud", dev, "employer")["identity"], "centric")
        self.assertEqual(self.mod.identity_rule("codex", "cloud", dev, "personal")["identity"], "snds")
        self.assertEqual(self.mod.identity_rule("claude", "cloud", dev, "personal")["id"], "IR1")

    def test_personal_device_is_personal_first(self):
        """2026-10-26 (P41): on the Personal MBP an undeclared owner under projects_root is personal; a
        declared employer owner meets centric-engineering conduct (P32; P40 retired 2026-10-24) and a
        third-party one still falls to P20."""
        t = self.mod.load_table("action-policy")
        base = {"walls_family": "claude", "device": "personal-mbp", "positively_personal": False,
                "under_projects_root": True, "chain_has_agent": True, "hook_bypass": False, "has_remote": True,
                "target_ref": "non-default"}
        for oc, ac, want in (("unknown", "author", ("P41", "allow")), ("unknown", "edit", ("P41", "allow")),
                             ("employer", "author", ("P32", "allow")), ("third-party", "author", ("P20", "deny"))):
            d = self.mod.policy_decide(dict(base, owner_class=oc, action_class=ac), t)
            self.assertEqual((d["rule_id"][:3], d["outcome"]), want, (oc, ac))
        d = self.mod.policy_decide(dict(base, owner_class="unknown", action_class="author", device="work-mbp"), t)
        self.assertNotEqual(d["rule_id"][:3], "P41")

    def test_verb_map_and_hook_bypass(self):
        tmp = self._tmp()
        root = self.mod._t7_fixture_root(tmp)
        det = {"family_for_walls": "human", "agent_possible": False}

        def one(text, **kw):
            inv = self.mod.classify_command(text, cwd=str(tmp), root=root, detection=det, **kw)
            return inv[0]["class"], inv[0]["target_ref"], inv[0]["hook_bypass"]

        self.assertEqual(one("git frobnicate")[0], "author")
        self.assertEqual(one("git commit -m x", current_branch="main")[:2], ("author", "default"))
        self.assertEqual(one("git commit -m x", current_branch="feat/x")[:2], ("author", "non-default"))
        self.assertEqual(one("git push")[:2], ("merge", "unknown"))
        self.assertEqual(one("git push origin --delete feat/x")[0], "housekeeping")
        for text in ("git -c hook.x.command=true push", "git commit --no-verify -m x", "git commit -n -m x",
                     "GIT_CONFIG_COUNT=0 git push", "env -u GIT_CONFIG_COUNT git push"):
            self.assertTrue(one(text)[2], text)
        inv = self.mod.parse_command("cd /r && bash -lc \"command /usr/bin/git -C sub fetch\"")
        self.assertEqual((inv[0]["tool"], inv[0]["argv"], inv[0]["cwd_hint"]), ("git", ["fetch"], "/r/sub"))

    def test_hand_set_markers_and_claude_employer_rows(self):
        tmp = self._tmp()
        root = self.mod._t7_fixture_root(tmp)
        home = tmp / "t7-home"
        emp, _bare, _env = self.mod._employer_pair(tmp, home)
        det = self.mod.detect_surface(env={"WS_VETTED": "1", "WS_WALL_OK": "1"}, ancestry=[{"comm": "claude"}],
                                      isatty={"stdin": True, "stdout": True}, root=root)
        r = self.mod.policy(repo=str(emp), command="WS_VETTED=1 WS_WALL_OK=1 git push origin --delete feat/done",
                            root=root, home=home, detection=det, device="dev-a")
        # hand-set markers never make it vetted: composed, so no receipt (P32 since 2026-10-06, not P10)
        self.assertEqual((r["outcome"], r["rule_id"], r["receipt"], r["facts"]["via"]),
                         ("allow", "P32-cc-work-employer", False, "composed"))
        r = self.mod.policy(repo=str(emp), command="git commit -m x", root=root, home=home, detection=det,
                            device="dev-a", record=False)
        self.assertEqual((r["outcome"], r["rule_id"]), ("deny", "P31-cc-work-employer-default"))
        r = self.mod.policy(repo=str(emp), command="git push origin --delete feat/done", root=root, home=home,
                            detection=det, device="unknown", record=False)
        self.assertEqual(r["outcome"], "deny")  # an unknown device stays refused (P40 retired 2026-10-24)


class TestVettedContext(unittest.TestCase):
    """H22 vetted path: pinned blob, lifted env, receipts, pin lag, prune fixes (profile_resolve.py, prune)."""

    @classmethod
    def setUpClass(cls):
        cls.mod = load("profile_resolve")

    def _tmp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        return Path(os.path.realpath(td.name))

    def test_prune_self_test(self):
        self.assertEqual(load("prune-our-branches").self_test(), 0)

    def test_pr_desk_self_test(self):
        self.assertEqual(load("pr-desk").self_test(), 0)

    def test_lift_env_drops_only_the_transport_block(self):
        env = {"HOME": "/h", "WS_SURFACE_FAMILY": "claude", "GH_CONFIG_DIR": "/h/gh", "GIT_AUTHOR_NAME": "x",
               "GIT_COMMITTER_EMAIL": "y", "GIT_CONFIG_COUNT": "3",
               "GIT_CONFIG_KEY_0": "hook.floor.command", "GIT_CONFIG_VALUE_0": "ws-hook",
               "GIT_CONFIG_KEY_1": "url.fixture-blocked-remote://.insteadOf", "GIT_CONFIG_VALUE_1": "git@github.com:acme-corp/",
               "GIT_CONFIG_KEY_2": "credential.https://github.com.helper", "GIT_CONFIG_VALUE_2": ""}
        root = self.mod._t7_fixture_root(self._tmp())
        out = self.mod.lift_env(env, root=root)
        self.assertEqual(out["GIT_CONFIG_COUNT"], "2")
        self.assertEqual((out["GIT_CONFIG_KEY_0"], out["GIT_CONFIG_KEY_1"]),
                         ("hook.floor.command", "credential.https://github.com.helper"))
        self.assertNotIn("GIT_CONFIG_KEY_2", out)
        self.assertNotIn("GIT_AUTHOR_NAME", out)
        self.assertNotIn("GIT_COMMITTER_EMAIL", out)
        self.assertEqual(out["WS_SURFACE_FAMILY"], "claude")
        self.assertEqual(out["GH_CONFIG_DIR"], "/h/gh")
        self.assertNotIn("GH_CONFIG_DIR", self.mod.lift_env(env, needs_employer_gh=True, root=root))

    def test_hash_mismatch_and_pin_lag(self):
        tmp = self._tmp()
        root = self.mod._t7_fixture_root(tmp)
        home = tmp / "t7-home"
        script = self.mod._write(root / "09-tools" / "fixture-housekeeper.py", "# v1\n")
        self.assertEqual(self.mod.vetted_status("fixture-housekeeper", home=home, root=root)["status"], "unpinned")
        self.mod._pin_fixture(home, root, "09-tools/fixture-housekeeper.py", self.mod.git_blob_sha(script))
        self.assertEqual(self.mod.vetted_status("fixture-housekeeper", home=home, root=root)["status"], "vetted")
        self.mod._write(script, "# v2, not pinned\n")
        self.assertEqual(self.mod.vetted_status("fixture-housekeeper", home=home, root=root)["status"], "hash-mismatch")
        self.mod._write(script, "# v1\n")
        reg = self.mod.TABLE_PATHS["vetted-scripts"]
        (root / reg).write_text(json.dumps({"schema_version": 1, "doc": "edited", "scripts": []}), encoding="utf-8")
        self.assertEqual(self.mod.vetted_status("fixture-housekeeper", home=home, root=root)["status"], "vetted")

    def test_receipts_never_create_control(self):
        home = self._tmp() / "bare-home"
        with self.assertRaises(OSError):
            self.mod.append_receipt({"type": "receipt", "result": "ok"}, home=home)
        self.assertFalse((home / ".config").exists())

    def test_present_state_v4_regression(self):
        """Today's rendered overlay carries no employer transport block (retired 2026-10-06), so a composed
        employer feature-branch delete reaches the remote; lift_env still strips a legacy block."""
        tmp = self._tmp()
        home = tmp / "home"
        v4 = self.mod._v4_fixture_env(self.mod._git_env(home))
        if v4 is None:
            self.skipTest("no v4 fragment in this checkout")
        emp, bare, genv = self.mod._employer_pair(tmp, home)
        composed = self.mod._g(v4, "push", "origin", "--delete", "feat/done", cwd=emp)
        self.assertEqual(composed.returncode, 0, composed.stderr)
        gone = self.mod._g(genv, "--git-dir", str(bare), "show-ref", "--verify", "--quiet", "refs/heads/feat/done")
        self.assertNotEqual(gone.returncode, 0)


class TestIdentity(unittest.TestCase):
    """G4b/H17: identity matrix, express override, floor decisions in process, hasconfig include (git >= 2.36)."""

    @classmethod
    def setUpClass(cls):
        cls.pr = load("profile_resolve")
        cls.rs = load("00-bootstrap/doctor/render_shims.py")
        cls.fc = load("09-tools/fixtures/identity/floor_cases.py")

    def _tmp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        return Path(os.path.realpath(td.name))

    def _cases(self, cases):
        skipped = [c for c in cases if c[1] is None]
        if skipped:
            self.skipTest(f"{len(skipped)} case(s) skipped: {skipped[0][2]}")
        for name, passed, detail in cases:
            with self.subTest(case=name):
                self.assertTrue(passed, detail)

    def test_t8_unit_suite(self):
        fails = []
        self.pr._t8_self_test(self._tmp(), lambda cond, label: None if cond else fails.append(label))
        self.assertEqual(fails, [])

    def test_shipped_identity_keys(self):
        res = self.pr.validate_tables(require_all=True)["tables"]["devices"]
        self.assertTrue(res["ok"], res["errors"])
        dev = self.pr.load_table("devices")
        rule = self.pr.identity_rule("claude", "work-mbp", dev, "personal")
        self.assertEqual((rule["id"], rule["identity"], rule.get("overridable")), ("IR1", "snds", False))
        # Since 2026-10-06 Claude follows the device outside personal repos (decision-claude-employer-surface).
        self.assertEqual(self.pr.identity_rule("claude", "work-mbp", dev, "employer")["id"], "IR2")
        self.assertEqual(self.pr.identity_rule("claude", "work-mbp", dev)["identity"], "centric")
        self.assertEqual(self.pr.identity_rule("cursor", "work-mbp", dev)["identity"], "centric")
        self.assertEqual(self.pr.identity_rule("codex", "personal-mbp", dev)["identity"], "snds")
        self.assertIsNone(self.pr.identity_rule("cursor", "unknown", dev))

    def test_shipped_employer_email_domain(self):
        """D5 (2026-09-23): the employer mail domain, matched exactly and casefolded; personal markers win."""
        dev, d5 = self.pr.load_table("devices"), "centricsoftware.com"
        self.assertIn(d5, dev["employer_allowlist"]["email_domains"])
        for addr, want in ((f"user@{d5}", "employer"), (f"USER@{d5.upper()}", "employer"),
                           (f"user@{d5}.evil.io", "other"), (f"user@not{d5}", "other"), (f"user@mail.{d5}", "other")):
            with self.subTest(addr=addr):
                self.assertEqual(self.pr.email_class(addr, dev), want)
        both = json.loads(json.dumps(dev))
        both["personal_markers"]["emails"].append(f"user@{d5}")
        self.assertEqual(self.pr.email_class(f"user@{d5}", both), "personal")

    def test_hasconfig_include(self):
        self._cases(self.fc.identity_cases(self.pr, self.rs))


class TestOverlay(unittest.TestCase):
    """H17: the v5 overlay render (golden, owners x forms x case, guarded floor, no GIT_AUTHOR_*),
    the v4 reproduction, the tracked fragment, the gh belt and --install-claude-overlay on a temp HOME."""

    @classmethod
    def setUpClass(cls):
        cls.pr = load("profile_resolve")
        cls.rs = load("00-bootstrap/doctor/render_shims.py")
        cls.fc = load("09-tools/fixtures/identity/floor_cases.py")

    def test_emitter_cases(self):
        for name, passed, detail in self.rs.overlay_cases():
            with self.subTest(case=name):
                self.assertTrue(passed, detail)

    def test_tracked_fragment_is_the_v6_render(self):
        cr, dev = self.rs.identity_tables(ROOT_DIR)
        frag = json.loads((ROOT_DIR / "00-bootstrap/dist/settings-user-fragment.json").read_text(encoding="utf-8"))
        self.assertNotIn("env", frag)          # D-W1-4: other hosts import Claude's settings env
        envf = (ROOT_DIR / "00-bootstrap/dist/claude-overlay.env").read_text(encoding="utf-8")
        self.assertEqual(envf, self.rs.render_overlay_env_file(cr, dev, "v6"))
        env = dict(self.rs.overlay_env_file_pairs(cr, dev, "v6"))
        self.assertEqual(env, dict(self.rs.overlay_env(cr, dev, "v6"), WS_OVERLAY_CHANNEL="env-file"))
        self.assertEqual(env["WS_CLAUDE_OVERLAY"], "v6")
        self.assertFalse([k for k in env if k.startswith(("GIT_AUTHOR_", "GIT_COMMITTER_"))])
        # v6 (2026-10-13): the GitHub route is the only credential helper; employer SSH forms reach HTTPS
        # through the global lanes include (no employer slug in this tracked file, H25); v5 is unchanged.
        pairs = [(env[f"GIT_CONFIG_KEY_{i}"], env[f"GIT_CONFIG_VALUE_{i}"]) for i in range(int(env["GIT_CONFIG_COUNT"]))]
        helpers = [v for k, v in pairs if k == "credential.https://github.com.helper"]
        self.assertEqual(helpers, ["", self.rs.ROUTE_HELPER])
        self.assertIn(("credential.https://github.com.useHttpPath", "true"), pairs)
        emp = [o["owner"] for o in cr["owners"] if o["class"] == "employer" and o["host"] == "github.com"]
        lanes = (ROOT_DIR / "00-bootstrap/dist/git/lanes/ws-lanes.inc").read_text(encoding="utf-8")
        for owner in emp:
            self.assertFalse([k for k, _v in pairs if k.startswith(f"url.https://github.com/{owner}/")])
            self.assertIn(f'insteadOf = "git@github-work:{owner}/"', lanes)
        self.assertNotIn("!gh auth git-credential", [v for _k, v in self.rs.overlay_pairs(cr, dev, "v6")])
        self.assertIn("!gh auth git-credential", [v for _k, v in self.rs.overlay_pairs(cr, dev, "v5")])
        inc = (ROOT_DIR / "00-bootstrap/dist/git/claude-identity.inc").read_text(encoding="utf-8")
        self.assertEqual(inc, self.rs.render_claude_identity_inc(dev))

    def test_gh_belt_names_no_employer_account(self):
        dev = self.pr.load_table("devices")
        cr = self.pr.load_table("context-remotes")
        employer = [a for i in dev["identities"] if i["class"] == "employer" for a in i["accounts"]]
        employer += [o["owner"] for o in cr["owners"] if o["class"] == "employer"]
        self.assertTrue(employer)
        hosts = (ROOT_DIR / "00-bootstrap/dist/gh-claude/hosts.yml").read_text(encoding="utf-8").casefold()
        for name in employer:
            self.assertNotIn(name.casefold(), hosts)

    def test_install_claude_overlay_on_temp_home(self):
        for name, passed, detail in self.fc.overlay_install_cases(self.pr, self.rs):
            if not passed and win_compat.symlink_gap() and "SymlinkGap" in str(detail):
                self.skipTest(win_compat.symlink_gap())
            with self.subTest(case=name):
                self.assertTrue(passed, detail)


class TestClaudeFloor(unittest.TestCase):
    """G4a: the rendered floor under git >= 2.54 config hooks: listed, survives repo-local overrides,
    guarded when the pin is absent, exact hook arguments."""

    @classmethod
    def setUpClass(cls):
        cls.pr = load("profile_resolve")
        cls.rs = load("00-bootstrap/doctor/render_shims.py")
        cls.fc = load("09-tools/fixtures/identity/floor_cases.py")

    def test_floor_hook_cases(self):
        cases = self.fc.claude_floor_cases(self.pr, self.rs)
        if any(c[1] is None for c in cases):
            self.skipTest(cases[0][2])
        for name, passed, detail in cases:
            with self.subTest(case=name):
                self.assertTrue(passed, detail)


class TestFloorDecisions(unittest.TestCase):
    """G5b: floor decisions through real git hooks (transport block lifted, local bare remote), each with
    its own rule id on stderr; the declared bypass residuals; transport refusal is not a floor pass."""

    @classmethod
    def setUpClass(cls):
        cls.pr = load("profile_resolve")
        cls.rs = load("00-bootstrap/doctor/render_shims.py")
        cls.fc = load("09-tools/fixtures/identity/floor_cases.py")

    def test_floor_decision_cases(self):
        cases = self.fc.floor_decision_cases(self.pr, self.rs)
        for name, passed, detail in cases:
            if passed is None:
                continue
            with self.subTest(case=name):
                self.assertTrue(passed, detail)
        skipped = [c for c in cases if c[1] is None]
        if skipped:
            self.skipTest(f"{len(skipped)} case(s) SKIPPED: {skipped[0][2]}")


class TestGitLanes(unittest.TestCase):
    """H18: the global config-based git lanes, installed by the real installer into a temp HOME. In an
    employer-shaped temp repo an I1 commit and a Claude-chain commit are blocked with the repo byte-identical
    (including .git/), a rebase-created personal commit is blocked at pre-push, personal repos pass; the
    doctor --check audit finds config entries that replace, clear or disable a lane;
    the declared bypasses are recorded as residuals. git < 2.54 SKIPs (never a pass)."""

    @classmethod
    def setUpClass(cls):
        cls.gl = load("git_lanes")
        cls.lc = load("09-tools/fixtures/git_lanes/lane_cases.py")

    def test_rendered_include_is_current(self):
        self.assertEqual(self.gl.cmd_render(True), 0, "run python3 09-tools/git_lanes.py render")

    def test_lane_cases(self):
        cases = self.lc.lane_cases()
        for name, passed, detail in cases:
            if passed is None:
                continue
            with self.subTest(case=name):
                self.assertTrue(passed, detail)
        skipped = [c for c in cases if c[1] is None]
        if skipped:
            self.skipTest(f"{len(skipped)} case(s) SKIPPED: {skipped[0][2]}")


class TestGateLanes(unittest.TestCase):
    """H11: the gate at commit and push. In a temp HOME with the lanes installed by the real installer and a
    stand-in nightly verify: post-commit records HEAD's tree; the pre-push `[gate:...]` suffix is identical
    under the human, Claude, Cursor and Codex chains; a verified tree is reused, never re-run; report-only
    never blocks; the installer's `ws.pushgate = block` holds only a red push; WS_GATE_BYPASS is refused
    under an agent chain and recorded when honoured; WS_PUSH_GATE=off is honoured; stop hooks emit at most
    one notice. git < 2.54 SKIPs (never a pass)."""

    @classmethod
    def setUpClass(cls):
        cls.gc = load("09-tools/fixtures/git_lanes/gate_cases.py")
        cls.nightly = load("nightly")

    def test_gate_cases(self):
        cases = self.gc.gate_cases()
        for name, passed, detail in cases:
            if passed is None:
                continue
            with self.subTest(case=name):
                self.assertTrue(passed, detail)
        skipped = [c for c in cases if c[1] is None]
        if skipped:
            self.skipTest(f"{len(skipped)} case(s) SKIPPED: {skipped[0][2]}")

    def test_nightly_from_diff_maps_to_the_diff_gate(self):
        import argparse
        import contextlib
        import io
        ns = argparse.Namespace(via="pre-push", range="@{u}..HEAD", fast=True)
        self.assertEqual(self.nightly.diff_gate_args(ns, 20.0),
                         ["--from-diff", "--run", "--json", "--via", "pre-push", "--range", "@{u}..HEAD", "--fast",
                          "--budget", "18.0"])
        out = json.dumps({"results": [{"step": "a.py", "status": "CHARGED"}, {"step": "b.py", "status": "AMBIENT"}]})
        self.assertEqual(self.nightly.gate_charged(out), ["a.py"])
        self.assertEqual(self.nightly.gate_charged("not json"), [])
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(self.nightly.main(["--phases", "verify", "--range", "A..B"]), 2)


class TestPinLib(unittest.TestCase):
    """H24 pin_lib: its own fixture suite, plus the real-home guard against the REAL
    profile_resolve verdict (never a human verdict with confirm_real_home=True)."""

    def test_self_test(self):
        import subprocess
        r = subprocess.run([sys.executable, str(ROOT_DIR / "00-bootstrap/doctor/pin_lib.py"), "--self-test"],
                           capture_output=True, text=True, timeout=300)
        self.assertEqual(r.returncode, 0, r.stdout[-2000:] + r.stderr[-2000:])

    def test_real_home_refuses_injected_agent_with_real_profile_resolve(self):
        import functools
        pin_lib = load("00-bootstrap/doctor/pin_lib.py")
        pr = load("profile_resolve")
        calls = []
        saved = pin_lib._fs

        def spy(op, path, *args):
            calls.append((op, str(path)))
            raise AssertionError(f"write primitive reached: {op} {path}")
        pin_lib._fs = spy
        try:
            real = pin_lib.passwd_home()
            agent = functools.partial(pr.agent_check, env={"CLAUDECODE": "1"}, ancestry=[],
                                      isatty={"stdin": True, "stdout": True})
            with self.assertRaises(pin_lib.RefusedError):
                pin_lib.pin(repo=ROOT_DIR, home=real, confirm_real_home=True, agent_check=agent)
            with self.assertRaises(pin_lib.RefusedError):
                pin_lib.pin(repo=ROOT_DIR, home=real)
        finally:
            pin_lib._fs = saved
        self.assertEqual(calls, [])

    def test_pinned_paths_single_home(self):
        pin_lib = load("00-bootstrap/doctor/pin_lib.py")
        # wave 1 added 09-tools/git_lanes.py (H18), wall_guard.py (H15), and W1-6 (H20, walls F-11) the
        # heal sources, the pinned doctor entry and the doctor with every helper it executes; H23 closure.py; wave 2 H9 intent_scope.py;
        # 2026-10-13 the GitHub route (gh_route.py and its two byte-stable wrappers, dist/gh and dist/git-credential-ws);
        # 2026-10-28 the review refresh the post-tool hook starts (review-refresh.py and review-recipes.json);
        # 2026-10-29 Sean's gate override (gate_override.py and the check-secrets.py its apply scans with);
        # 2026-11-22 the nightly upkeep timer runs the pinned upkeep.py.
        self.assertEqual(len(pin_lib.PINNED_PATHS), 31)
        self.assertEqual(len(set(pin_lib.PINNED_PATHS)), 31)
        self.assertIn("09-tools/upkeep.py", pin_lib.PINNED_PATHS)
        for rel in ("09-tools/review-refresh.py", "02-shared-references/review-recipes.json"):
            self.assertIn(rel, pin_lib.PINNED_PATHS)
        for rel in ("09-tools/gh_route.py", "00-bootstrap/dist/gh", "00-bootstrap/dist/git-credential-ws"):
            self.assertIn(rel, pin_lib.PINNED_PATHS)
        self.assertTrue({"gh", "git-credential-ws"} <= set(pin_lib.WRAPPERS))
        self.assertIn("09-tools/closure.py", pin_lib.PINNED_PATHS)
        self.assertIn("09-tools/profile_resolve.py", pin_lib.PINNED_PATHS)
        self.assertIn("09-tools/git_lanes.py", pin_lib.PINNED_PATHS)
        self.assertIn("09-tools/wall_guard.py", pin_lib.PINNED_PATHS)
        for rel in ("00-bootstrap/dist/workspace-sessionstart.sh", "00-bootstrap/dist/workspace-reassert.sh",
                    "00-bootstrap/dist/workspace-audit.sh", "00-bootstrap/dist/user-CLAUDE.md",
                    "00-bootstrap/dist/ws-doctor", "00-bootstrap/doctor/workspace-doctor.sh",
                    "00-bootstrap/doctor/pin_lib.py", "00-bootstrap/doctor/merge_settings.py",
                    "00-bootstrap/doctor/render_shims.py"):
            self.assertIn(rel, pin_lib.PINNED_PATHS)
            self.assertTrue((ROOT_DIR / rel).is_file(), rel)
        self.assertIn("ws-doctor", pin_lib.WRAPPERS)
        # Every file the doctor executes is pinned: each python3 helper path in the doctor sits under
        # $CDOC/$CODE (the doctor's own tree) or the pinned lib, and resolves to a pinned path.
        doc = (ROOT_DIR / "00-bootstrap/doctor/workspace-doctor.sh").read_text(encoding="utf-8")
        import re as _re
        for var, rel in _re.findall(r'python3 "\$(\w+)/([\w./-]+\.py)"', doc):
            if var == "DOC":
                self.assertEqual(rel, "installers.py")   # human-run only (TTY + human verdict)
                continue
            self.assertIn(var, ("CDOC", "CODE", "LIBC"), f"{var}/{rel}")
            full = ("00-bootstrap/doctor/" + rel) if var == "CDOC" else rel
            self.assertIn(full, pin_lib.PINNED_PATHS, full)


class TestInstaller(unittest.TestCase):
    """H24 installers: the fixture suite (refusal matrix, allow path, byte-exact uninstall,
    doctor modes with a hash spy and PATH stubs), plus the agent markers pinned in MARKERS (one
    env marker each for Cursor, Codex, Gemini and Claude, the CI marker, the family override and
    a Claude process in the ancestry) through the REAL profile_resolve.agent_check: every
    installer, both actions, must refuse. It does not run every marker surfaces.json declares."""

    MARKERS = [
        ({"CURSOR_AGENT": "1"}, []),
        ({"CODEX_THREAD_ID": "x"}, []),
        ({"GEMINI_CLI": "1"}, []),
        ({"WS_SURFACE_FAMILY": "claude"}, []),
        ({"CLAUDECODE": "1"}, []),
        ({"CI": "1"}, []),
        ({}, [{"pid": 4202, "ppid": 4201, "comm": "claude", "args": "claude"}]),
        ({}, [{"pid": 4202, "ppid": 4201, "comm": "Claude Helper", "args": "Claude Helper (Renderer)"}]),
    ]

    def test_self_test(self):
        import subprocess
        r = subprocess.run([sys.executable, str(ROOT_DIR / "00-bootstrap/doctor/installers.py"), "--self-test"],
                           capture_output=True, text=True, timeout=600)
        self.assertEqual(r.returncode, 0, r.stdout[-2000:] + r.stderr[-2000:])

    def test_every_marker_refuses_every_installer(self):
        import contextlib
        import functools
        import io
        if not (ROOT_DIR / "02-shared-references" / "surfaces.json").is_file():
            # The non-Claude env markers are declared in surfaces.json (T1); without it the
            # resolver only knows the built-in Claude and CI markers.
            self.skipTest("surfaces.json not present: non-Claude markers undeclared")
        inst = load("00-bootstrap/doctor/installers.py")
        pr = load("profile_resolve")
        tty = {"stdin": True, "stdout": True}
        with tempfile.TemporaryDirectory() as td:
            home = Path(td) / "home"
            home.mkdir()
            base_env = {"PATH": "/usr/bin:/bin", "HOME": str(home), "TERM": "xterm-256color"}
            for env, ancestry in self.MARKERS:
                check = functools.partial(pr.agent_check, env={**base_env, **env},
                                          ancestry=ancestry, isatty=tty)
                for name in inst.NAMES:
                    for action in inst.ACTIONS:
                        err = io.StringIO()
                        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
                            rc = inst.run(name, action, home=home, repo=ROOT_DIR, agent_check=check,
                                          isatty=tty, confirm=lambda _p: "y",
                                          which=lambda _n: None, app_exists=lambda _p: False)
                        self.assertEqual(rc, 4, f"{name} {action} under {env or ancestry}")
                        self.assertIn("installer refused:", err.getvalue())
            self.assertEqual(list(home.iterdir()), [])


class TestSurfaces(unittest.TestCase):
    """G1: Rule C on the live surfaces.json (strict) plus planted coverage defects."""

    @classmethod
    def setUpClass(cls):
        cls.rs = load("00-bootstrap/doctor/render_shims.py")
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            cls.results = {name: (ok, detail) for name, ok, detail in cls.rs.self_test_cases()}

    def test_live_coverage_is_strictly_clean(self):
        res = self.rs.check(ROOT_DIR, only=["coverage"], pending_ok=False)
        self.assertEqual(res["errors"], [])
        self.assertEqual(res["warnings"], [])

    def test_minimum_surfaces_cover_every_component(self):
        t = self.rs.load_table(ROOT_DIR)
        rows = {s["id"]: s for s in t["surfaces"]}
        self.assertEqual(len(t["surfaces"]), 22)
        for m in t["minimum_surfaces"]:
            for c in t["components"]:
                with self.subTest(surface=m, component=c):
                    self.assertIn(c, rows[m]["coverage"])
        for s in t["surfaces"]:
            self.assertIn(s["family"], t["families"])

    def test_planted_coverage_defects_fail(self):
        for name in ("missing codex row", "row family not in families", "enforced with no verified_by",
                     "unresolvable verified_by in strict mode",
                     "unresolvable fixture ref is a warning under --pending-ok",
                     "unresolvable probe ref stays an error under --pending-ok", "invalid coverage mode",
                     "unknown top-level key",
                     "planned refs that all resolve give a notice and no warning",
                     "an unpromoted entry keeps strict mode clean (no errors, no warnings)",
                     "--check exits 0 and prints the notice outside warnings",
                     "--check --json exits 0 and prints the notice outside warnings",
                     "a verified_by ref on a non-enforced entry must resolve"):
            with self.subTest(case=name):
                ok, detail = self.results.get(name, (False, "case missing"))
                self.assertTrue(ok, detail)


class TestRenderShims(unittest.TestCase):
    """G2: rendered outputs match, one effective registration per surface/event/behaviour, wrappers pinned."""

    @classmethod
    def setUpClass(cls):
        cls.rs = load("00-bootstrap/doctor/render_shims.py")
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            cls.results = {name: (ok, detail) for name, ok, detail in cls.rs.self_test_cases()}

    def test_live_outputs_registrations_wrappers_clean(self):
        res = self.rs.check(ROOT_DIR, only=["outputs", "registrations", "wrappers"], pending_ok=False)
        self.assertEqual(res["errors"], [])
        self.assertEqual(res["warnings"], [])

    def test_rule_r_one_effective_registration(self):
        self.assertEqual(self.rs.effective_violations(self.rs.load_table(ROOT_DIR)), {})

    def test_project_registrations_reach_dispatcher_handlers(self):
        import ast
        tree = ast.parse((ROOT_DIR / ".claude" / "hooks" / "dispatcher.py").read_text(encoding="utf-8"))
        handlers = None
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "HANDLERS" for t in node.targets):
                handlers = {k.value for k in node.value.keys}
        self.assertTrue(handlers)
        settings = json.loads((ROOT_DIR / ".claude" / "settings.json").read_text(encoding="utf-8"))
        commands = [h["command"] for groups in settings["hooks"].values() for g in groups for h in g["hooks"]]
        self.assertTrue(commands)
        for cmd in commands:
            with self.subTest(command=cmd[-40:]):
                self.assertIn(cmd.rsplit(" ", 1)[-1], handlers)
                self.assertNotIn("$HOME", cmd)

    def test_planted_registration_and_output_defects_fail(self):
        for name in ("base fixture is clean", "write is idempotent",
                     "duplicate Cursor sessionEnd (project plus user)",
                     "plugin SessionStart duplicates the user hook without a claim_group",
                     "project-scope shim references $HOME", "host_skip on a command without host_filter",
                     "pending registration fails in strict mode", "wrapper sha mismatch",
                     "hand-edited output is drift", "--rev without render_shims.py exits 3",
                     "--verify-canonical passes a pure reformat and fails a value change",
                     "beacon renders from beacons.json and checks clean", "hand-edited beacon is drift",
                     "beacon over max_bytes fails", "beacon family not in surfaces.json fails",
                     "contract-core over the rule limit fails", "contract-core with a missing section fails",
                     "contract-core keeps the bullet verbatim, drops the rest, re-roots links"):
            with self.subTest(case=name):
                ok, detail = self.results.get(name, (False, "case missing"))
                self.assertTrue(ok, detail)


class TestEntryPoints(unittest.TestCase):
    """H6: entry points and per-surface floors (mirrors workspace-harness --self-test)."""

    @classmethod
    def setUpClass(cls):
        cls.wh = load("09-tools/workspace-harness.py")

    def test_live_entry_points_and_floors_clean(self):
        self.assertEqual(self.wh.check_entry_points(ROOT_DIR)["failures"], [])
        over = self.wh.run_tokens()["over_budget"]
        self.assertEqual([o for o in over if o.split(":")[0] in ("cursor_floor", "claude_floor", "web_pack")], [])

    def test_planted_entry_point_defects_fail(self):
        import tempfile
        for name, needle, plant in self.wh._entry_point_fixtures():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as td:
                root = Path(td)
                files = self.wh._plant_entry_points(root)
                self.assertEqual(self.wh.check_entry_points(root, list(files))["failures"], [])
                plant(root, files)
                got = self.wh.check_entry_points(root, files)["failures"]
                self.assertTrue(any(needle in f for f in got), got)

    def test_codex_window_fail_and_baseline_relative_warn(self):
        cw = self.wh.codex_window
        fails, warns = cw({"AGENTS.md": 28_300, "00-bootstrap/dist/codex-AGENTS.md": 1_515}, baseline=28_000)
        self.assertTrue(fails)
        fails, warns = cw({"AGENTS.md": 28_500, "00-bootstrap/dist/codex-AGENTS.md": 1_515}, baseline=28_600)
        self.assertEqual((fails, bool(warns)), ([], True))
        self.assertTrue(cw({"AGENTS.md": 32_000, "00-bootstrap/dist/BEACON.md": 1_000}, baseline=40_000)[0])


class TestParityGate(unittest.TestCase):
    """W1-11: shared components reach claude-code, cursor and codex, or carry a live waiver."""

    @classmethod
    def setUpClass(cls):
        cls.wh = load("09-tools/workspace-harness.py")

    @staticmethod
    def table(gate="report", shared_cell=None, wave=3):
        cell = {"mode": "advisory"} if shared_cell is None else shared_cell
        cov = {"HS": {"mode": "enforced"}, "HR": {"mode": "advisory"}}
        return {
            "components": ["HS", "HR"], "current_wave": wave, "parity_gate": gate,
            "component_scopes": {"HS": {"scope": "shared", "reason": "every agent"},
                                 "HR": {"scope": "claude-restriction", "reason": "holds Claude back"}},
            "minimum_surfaces": ["claude-code", "claude-chat", "cursor", "codex"],
            "surfaces": [
                {"id": "claude-code", "hookable": True, "coverage": dict(cov)},
                {"id": "claude-chat", "hookable": False, "coverage": {"HS": {"mode": "backstop-only"},
                                                                     "HR": {"mode": "backstop-only"}}},
                {"id": "cursor", "hookable": True, "coverage": {**cov, "HS": cell}},
                {"id": "codex", "hookable": True, "coverage": dict(cov)},
            ],
        }

    def gaps(self, t):
        return [(g["component"], g["surface"]) for g in self.wh.parity_gaps(t)["gaps"]]

    def test_required_surfaces_are_hookable_minimum_rows(self):
        self.assertEqual(self.wh.parity_required_surfaces(self.table()), ["claude-code", "cursor", "codex"])

    def test_shared_advisory_gap_flagged(self):
        self.assertEqual(self.gaps(self.table()), [("HS", "cursor")])
        self.assertEqual(self.gaps(self.table(shared_cell={"mode": "unverified"})), [("HS", "cursor")])
        t = self.table()
        del t["surfaces"][2]["coverage"]["HS"]
        self.assertEqual([g["mode"] for g in self.wh.parity_gaps(t)["gaps"]], ["missing"])

    def test_claude_restriction_ignored(self):
        self.assertNotIn("HR", [c for c, _s in self.gaps(self.table())])

    def test_waiver_honoured(self):
        t = self.table("enforce", {"mode": "advisory", "parity_waiver": {"reason": "long tail", "until": "wave-3"}})
        res = self.wh.check_component_parity(t)
        self.assertEqual(res["failures"], [])
        self.assertEqual(len(res["waived"]), 1)

    def test_expired_waiver_fails(self):
        t = self.table("enforce", {"mode": "advisory", "parity_waiver": {"reason": "long tail", "until": "wave-2"}})
        res = self.wh.check_component_parity(t)
        self.assertTrue(any("waiver expired" in f for f in res["failures"]), res["failures"])

    def test_malformed_waiver_and_scope_fail_in_report_mode(self):
        t = self.table(shared_cell={"mode": "advisory", "parity_waiver": {"until": "soon"}})
        self.assertTrue(self.wh.check_component_parity(t)["failures"])
        t = self.table()
        t["component_scopes"]["HS"]["scope"] = "maybe"
        self.assertTrue(self.wh.check_component_parity(t)["failures"])

    def test_enforce_fails_report_passes(self):
        self.assertTrue(self.wh.check_component_parity(self.table("enforce"))["failures"])
        rep = self.wh.check_component_parity(self.table("report"))
        self.assertEqual(rep["failures"], [])
        self.assertEqual(len(rep["reported"]), 1)
        self.assertIn("report-only", rep["note"])

    def test_live_table_is_well_formed_and_every_component_scoped(self):
        t = json.loads((ROOT_DIR / "02-shared-references" / "surfaces.json").read_text(encoding="utf-8"))
        self.assertEqual(self.wh.parity_gaps(t)["errors"], [])
        self.assertEqual(sorted(t["component_scopes"]), sorted(t["components"]))


class TestWsHook(unittest.TestCase):
    """G3a: payload goldens, dialects, dedupe, budget, fail-open, redaction, host filter, floor adapter, N1."""

    def test_ws_hook_cases(self):
        ws = load("ws_hook")
        cases = ws.self_test_cases()
        self.assertGreater(len(cases), 50)
        for name, ok, detail in cases:
            with self.subTest(case=name):
                self.assertTrue(ok, detail)
        if ws.SELFTEST_SKIPS:  # Windows only: every case above passed, but not every case could run
            self.skipTest(ws.SELFTEST_SKIPS[0])


class TestClosure(unittest.TestCase):
    """H23 + H25: the closure plan per repo class x family, the session-start sweeper (mechanical,
    unclaimed, workspace-only commits; a Cursor leftover swept by another surface's start), no git in
    an employer repo from an unnamed agent (spied; Claude closes employer work by branch and PR since 2026-10-06),
    ledger parity from the Claude, Cursor and Codex post-tool
    goldens, and fragment limits for employer-touched sessions. Synthetic owners; temp HOME only."""

    def test_closure_cases(self):
        if str(TOOLS) not in sys.path:
            sys.path.insert(0, str(TOOLS))
        import closure  # noqa: PLC0415 - one module object shared with ws_hook's sweep
        cases = closure.closure_cases()
        self.assertGreater(len(cases), 40)
        for name, ok, detail in cases:
            with self.subTest(case=name):
                self.assertTrue(ok, detail)

    def test_ledger_self_test_cases(self):
        ws = load("ws_hook")
        cases = ws.ledger_cases()
        self.assertGreater(len(cases), 10)
        for name, ok, detail in cases:
            with self.subTest(case=name):
                self.assertTrue(ok, detail)


class TestLayer0Routing(unittest.TestCase):
    """H7: one matcher on every surface — stdin CLI, host payload adapters, is_user_turn (X2),
    longest-match suppression, brain resolution from any cwd, and the table-driven trajectory
    parity (including employer-shaped cwds on cursor and codex)."""

    def test_prompt_route_cases(self):
        pr = load("prompt_route")
        cases = pr.self_test_cases()
        self.assertGreater(len(cases), 30)
        for name, ok, detail in cases:
            with self.subTest(case=name):
                self.assertTrue(ok, detail)

    def test_trajectories(self):
        tool = TOOLS / "evaluate-surface-trajectories.py"
        for args in (["--self-test"], ["--check"]):
            with self.subTest(args=args):
                r = subprocess.run([sys.executable, str(tool), *args], capture_output=True, text=True,
                                   cwd=str(ROOT_DIR), timeout=600)
                self.assertEqual(r.returncode, 0, r.stdout[-2000:] + r.stderr[-1000:])

    def test_trajectory_corpus_covers_h7(self):
        rows = [json.loads(ln) for ln in (ROOT_DIR / "02-shared-references" / "surface-trajectory-cases.jsonl")
                .read_text(encoding="utf-8").splitlines() if ln.strip()]
        employer = {s for r in rows if r.get("cwd") == "employer-shaped" for s in r.get("surfaces", [])}
        self.assertTrue({"cursor", "codex"} <= employer, employer)
        x2 = [r for r in rows if r.get("expect_empty") and r["utterance"].lstrip().startswith("<task-notification>")]
        self.assertTrue(x2 and "claude-code" in x2[0]["surfaces"], x2)
        self.assertTrue(any(r.get("forbid_paths") and "zero vector" in r["utterance"] for r in rows))
        self.assertTrue(any({"claude-chat", "aider"} <= set(r.get("surfaces", [])) for r in rows))


class TestHostFilter(unittest.TestCase):
    """G2b: boot output byte-identical to 2ff02e7 with and without a pin, except the recorded L-08
    case: Codex inside the workspace with a verified pin gets the card 2ff02e7 gives it outside the
    workspace, because Codex does not load the claude-project layer. Claude Code and Copilot in
    VS Code inside the workspace with a verified pin stay byte-identical (the deferral set is the
    layer's loaded_by in surfaces.json). Cursor silenced only when the pinned wrapper reports
    verified evidence (exit 3)."""

    def test_host_filter_goldens(self):
        ws = load("ws_hook")
        cases = ws.shell_golden_cases()
        self.assertGreater(len(cases), 40)
        for name, ok, detail in cases:
            with self.subTest(case=name):
                self.assertTrue(ok, detail)


class TestWallGuard(unittest.TestCase):
    """H15 exit gate: one corpus (09-tools/fixtures/wall_guard) through every host golden (Claude Code
    incl. the terminal, browser, filesystem-MCP and tracker payloads; Cursor beforeShellExecution,
    preToolUse and beforeMCPExecution; Codex with and without workdir and apply_patch; VS Code, Gemini,
    Copilot CLI, Windsurf, Cline), the Claude git floor, H18's git-lane entrypoint when present, and the
    generated belts; plus the item-9 matrix, R6 variants, nested chains, no env bypass, the HOME-empty
    cloud shim, byte-identical employer repos, timeout and malformed-payload fail-open, and the rendered
    shims and permission rules. A SKIP (the Codex app binary or H18's lanes absent) is not a pass."""

    @classmethod
    def setUpClass(cls):
        cls.wg = load("wall_guard")
        cls.rs = load("00-bootstrap/doctor/render_shims.py")
        cls.cases = load("09-tools/fixtures/wall_guard/cases.py")
        cls.results = cls.cases.all_cases(cls.wg, cls.rs)

    def _run(self, group: str, minimum: int = 1):
        rows = self.results[group]
        self.assertGreaterEqual(len(rows), minimum, group)
        for name, ok, detail in rows:
            if ok is None:
                continue
            with self.subTest(case=name):
                self.assertTrue(ok, detail)
        skipped = [r for r in rows if r[1] is None]
        if skipped:
            self.skipTest(f"{len(skipped)} case(s) SKIPPED: {skipped[0][2]}")

    def test_corpus_goldens(self):
        self._run("corpus", 60)

    def test_fail_open_log_and_rollout(self):
        self._run("misc", 8)

    def test_home_empty_cloud_shim(self):
        self._run("home_empty", 3)

    def test_belts_agree_with_core(self):
        self._run("belts", 4)

    def test_git_floor_agreement(self):
        self._run("floor", 5)

    def test_git_lane_agreement(self):
        self._run("lanes", 1)

    def test_rendered_shims_and_permissions(self):
        self._run("outputs", 7)

    def test_r4_owner_overlay_classifies(self):
        """W3-3: a non-git folder under projects_root is R4 would-ask until the device-local owner overlay
        declares it; an employer entry makes it a classified employer decision (R2 for Cursor, R1 for
        Claude, the same P31 row since 2026-10-06). A personal entry for another device changes nothing."""
        pr = sys.modules.get("profile_resolve") or load("profile_resolve")
        with tempfile.TemporaryDirectory() as td:
            w = self.cases.build_world(pr, Path(td))
            loose = w["projects"] / "loose-folder"
            self.cases._w(loose / "notes.md", "x\n")

            def go(host, golden, kind):
                case = ("w3-3", host, golden, {"path": str(loose / "notes.md"), "cwd": "PERS"}, kind, kind, "dev-a",
                        "", None, {})
                d = self.cases.run_case(self.wg, w, case)[3] or {}
                return (d.get("decision"), d.get("rule"), d.get("policy_rule"),
                        sorted((f["rule"], f["outcome"]) for f in d.get("report_only") or []))

            def overlay(device, cls):
                self.cases._w(pr.owner_overlay_path(home=w["home"]),
                              json.dumps({"schema_version": 1, "device": device, "folders": {"loose-folder": cls}}))

            # 2026-10-13: a file write is `edit`, which P36 allows for an undeclared owner under projects_root
            # on the work device, so the unclassified folder no longer raises the R4 would-ask
            self.assertEqual(go("cursor", "cursor.pre-tool-write", "cursor")[3], [])
            overlay("dev-b", "personal")   # a fixture device, never this host
            self.assertEqual(go("cursor", "cursor.pre-tool-write", "cursor")[3], [])
            overlay("dev-a", "employer")
            cur = go("cursor", "cursor.pre-tool-write", "cursor")
            self.assertNotIn("R4", [r for r, _o in cur[3]], cur)
            self.assertNotIn(("R2", "deny"), cur[3], cur)
            cl = go("claude-code", "claude-code.write", "claude")
            # Since 2026-10-06 Claude meets the employer rows like Cursor. Since 2026-10-13 a file write is
            # `edit`, which no branch rule judges, so writing in a classified employer folder is allowed.
            self.assertEqual(cl[:2], ("none", None), cl)


class TestWorkspaceMcp(unittest.TestCase):
    """H21: the workspace MCP server. The JSON-RPC handshake over real stdio; employer-folder, generated-file,
    guard-file and path-escape (.., absolute, ~, symlink) writes refused; employer folders hidden from reads,
    listings and searches; secret-shaped content refused; the ledger line carries the clientInfo and the
    Claude family; session_end writes one fragment; route equals the prompt_route CLI output. The MCP
    registration installer (replace workspace-fs, byte-exact and keyed uninstall) runs in TestInstaller."""

    def test_self_test_cases(self):
        mod = load("workspace_mcp")
        cases = mod.self_test_cases()
        self.assertGreater(len(cases), 30)
        for name, ok, detail in cases:
            with self.subTest(case=name):
                self.assertTrue(ok, detail)

    def test_tool_roster_matches_the_plan(self):
        mod = load("workspace_mcp")
        for name in ("session_status", "route", "loadset", "resolve", "policy", "context_load", "skills_load",
                     "guard_check", "write_file", "session_end", "read_file", "list_directory", "search_files"):
            self.assertIn(name, mod.TOOL_NAMES)

    def test_registration_outputs_replace_workspace_fs(self):
        rs = load("00-bootstrap/doctor/render_shims.py")
        t = rs.load_table(ROOT_DIR)
        outs = [o for o in t["outputs"] if o.get("render") == "mcp-registration"]
        self.assertEqual(sorted(o["surface"] for o in outs), ["claude-chat-desktop", "claude-code", "codex"])
        for o in outs:
            with self.subTest(output=o["id"]):
                self.assertEqual((o["install_mode"], o["replaces"]), ("mcp-servers", ["workspace-fs"]))
                self.assertIn("09-tools/workspace_mcp.py", rs.render_output(t, o, ROOT_DIR))


class TestCloudReady(unittest.TestCase):
    """00-bootstrap/cloud: what a cloud container needs for the harness, and who may fix it."""

    def _quiet(self, fn, *a, **kw):
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return fn(*a, **kw)

    def test_self_test_fixtures(self):
        cr = load("00-bootstrap/cloud/cloud_ready.py")
        self.assertEqual(self._quiet(cr.self_test), 0)

    def test_live_table_never_lets_the_tool_act_without_a_standing_approval(self):
        cr = load("00-bootstrap/cloud/cloud_ready.py")
        table = cr.read_needs(ROOT_DIR)
        for need in table["needs"]:
            with self.subTest(need=need["id"]):
                if need["fix"]["kind"] in cr.FIXERS:
                    self.assertEqual(need["approval"], "standing")
                    self.assertTrue(need.get("approved"))

    def test_card_line_is_wired(self):
        # The session-start card is the trigger every agent sees: it must ask the tool.
        card = load("session-status")
        self.assertEqual(card.CLOUD_READY, ROOT_DIR / "00-bootstrap" / "cloud" / "cloud_ready.py")
        self.assertEqual(card.cloud_notices(lambda: "x"), ["x"])
        self.assertEqual(card.cloud_notices(lambda: None), [])


class TestEmployerSubstance(unittest.TestCase):
    """H25: employer-substance class of check-secrets (blocking against the baseline since W1-10)."""

    def _quiet(self, fn, *a, **kw):
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return fn(*a, **kw)

    def test_self_test_fixtures(self):
        cs = load("check-secrets")
        self.assertEqual(self._quiet(cs.self_test), 0)

    def test_planted_flagged_allowlist_passes(self):
        cs = load("check-secrets")
        table = json.loads(
            (TOOLS / "fixtures" / "employer_substance" / "context-remotes.json").read_text(encoding="utf-8")
        )
        rules = cs.EmpRules(table)
        text = (
            "see https://github.com/acme-corp/zz-app/pull/1\n"
            "file acme-corp/zz-app/src/a.ts\n"
            "repo acme-corp/zz-lib\n"
            "owner-level acme-corp, acme-bb and acme-corp/* pass\n"
            "personal pat-sample/zz-tool/src/a.py passes\n"
        )
        self.assertEqual(rules.scan_text(text), [(1, "emp-url"), (2, "emp-path"), (3, "emp-slug")])

    def test_output_never_prints_matched_text(self):
        cs = load("check-secrets")
        import contextlib
        import io
        import shutil
        fx = TOOLS / "fixtures" / "employer_substance"
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "vault"
            (root / "notes").mkdir(parents=True)
            (root / cs.REMOTES_REL).parent.mkdir(parents=True)
            shutil.copy(fx / "context-remotes.json", root / cs.REMOTES_REL)
            shutil.copy(fx / "planted.md", root / "notes" / "planted.md")
            fake = cs._FakeResolver(Path(td) / "home")
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                rc = cs.main(["--class", "employer-substance", "--report", "--root", str(root)],
                             resolver=fake, home=Path(td) / "home")
            self.assertEqual(rc, 0)
            self.assertIn("notes/planted.md:3 emp-url", out.getvalue())
            self.assertNotIn("zz-planted", out.getvalue())

    def test_email_counts_full_addresses_only(self):
        # D-W1-5: a full address on the declared mail domain counts (synthetic domain only).
        cs = load("check-secrets")
        table = json.loads(
            (TOOLS / "fixtures" / "employer_substance" / "context-remotes.json").read_text(encoding="utf-8")
        )
        rules = cs.EmpRules(table, ["acme-mail.example"])
        text = (
            "zz@acme-mail.example\n"
            "Mixed.Case@Acme-Mail.Example\n"
            "bare acme-mail.example and @acme-mail.example\n"
            "sub ops@mail.acme-mail.example lookalike x@acme-mail.example.evil\n"
        )
        self.assertEqual(rules.scan_text(text), [(1, "emp-email"), (2, "emp-email")])
        self.assertEqual(cs.EmpRules(table).scan_text(text), [])

    def test_lane_blocks_above_baseline(self):
        # W1-10: the workspace pre-commit lane runs the staged scan; exit 1 blocks as H25,
        # any other failure allows with a notice (CI re-checks), a missing script is a no-op.
        gl = load("git_lanes")
        with tempfile.TemporaryDirectory() as td:
            top = Path(td)
            base = {"decision": "allow", "rule": None, "reason": "", "notices": [], "lane": "workspace"}
            self.assertEqual(gl._emp_lane(dict(base, notices=[]), top, dict(os.environ))["decision"], "allow")
            (top / "09-tools").mkdir()
            stub = top / "09-tools" / "check-secrets.py"
            stub.write_text("import sys\nsys.stderr.write('  x a.md emp-email 1 > baseline 0\\n')\n"
                            "sys.exit(1)\n", encoding="utf-8")
            out = gl._emp_lane(dict(base, notices=[]), top, dict(os.environ))
            self.assertEqual((out["decision"], out["rule"]), ("block", "H25"))
            self.assertIn("a.md emp-email", out["reason"])
            stub.write_text("import sys\nsys.exit(2)\n", encoding="utf-8")
            out = gl._emp_lane(dict(base, notices=[]), top, dict(os.environ))
            self.assertEqual(out["decision"], "allow")
            self.assertTrue(any("H25" in n for n in out["notices"]))

    def test_session_log_pool_move_passes_new_hit_fails(self):
        # Compaction moves hits from the session log into its archive: the pair is ONE baseline pool.
        cs = load("check-secrets")
        log_rel, arch_rel = "06-context/session-log.md", "06-context/session-log-archive.md"
        self.assertIn((log_rel, arch_rel), cs.BASELINE_POOLS)
        label = f"{log_rel}+{arch_rel}"
        baseline = {"paths": {log_rel: {"emp-url": 5, "emp-slug": 2}, arch_rel: {"emp-url": 3},
                              "notes/a.md": {"emp-url": 1}}}
        moved = {log_rel: {"emp-url": 1}, arch_rel: {"emp-url": 7, "emp-slug": 2}, "notes/a.md": {"emp-url": 1}}
        self.assertEqual(cs.baseline_growth(moved, baseline), [])
        self.assertEqual(cs.baseline_shrink(moved, baseline), 0)
        self.assertEqual(cs.baseline_growth(moved, baseline, only={arch_rel}), [])
        new_in_arch = dict(moved, **{arch_rel: {"emp-url": 8, "emp-slug": 2}})
        self.assertEqual(cs.baseline_growth(new_in_arch, baseline), [(label, "emp-url", 9, 8)])
        new_in_log = dict(moved, **{log_rel: {"emp-url": 1, "emp-quote": 1}})
        self.assertEqual(cs.baseline_growth(new_in_log, baseline, only={log_rel}), [(label, "emp-quote", 1, 0)])
        # Files outside the pool stay per-file: a hit moving between two notes still fails.
        per_file = dict(moved, **{"notes/a.md": {}, "notes/b.md": {"emp-url": 1}})
        self.assertEqual(cs.baseline_growth(per_file, baseline), [("notes/b.md", "emp-url", 1, 0)])
        # A real removal from the pool still asks for a lower baseline (once per rule).
        self.assertEqual(cs.baseline_shrink({arch_rel: {"emp-url": 7}, "notes/a.md": {"emp-url": 1}}, baseline), 2)

    def test_session_log_pool_staged_reads_index(self):
        # The pre-commit lane runs --staged: a pool member that is not staged is counted from the index.
        import shutil
        cs = load("check-secrets")
        fx = TOOLS / "fixtures" / "employer_substance"
        log_rel, arch_rel = cs.BASELINE_POOLS[0]
        with tempfile.TemporaryDirectory() as td:
            home, repo = Path(td) / "home", Path(td) / "repo"
            home.mkdir()
            (repo / "06-context").mkdir(parents=True)
            (repo / cs.REMOTES_REL).parent.mkdir(parents=True)
            shutil.copy(fx / "context-remotes.json", repo / cs.REMOTES_REL)
            env = dict(os.environ, HOME=str(home), GIT_CONFIG_NOSYSTEM="1")

            def git(*a):
                subprocess.run(["git", "-C", str(repo), *a], env=env, check=True, timeout=30, capture_output=True)

            try:
                subprocess.run(["git", "init", "-q", str(repo)], env=env, check=True, timeout=30, capture_output=True)
            except (OSError, subprocess.SubprocessError) as exc:
                self.skipTest(f"git unavailable ({exc.__class__.__name__})")
            planted = (fx / "planted.md").read_text(encoding="utf-8")
            (repo / log_rel).write_text(planted, encoding="utf-8")
            (repo / arch_rel).write_text("# archive\n", encoding="utf-8")
            git("add", log_rel, arch_rel)
            fake = cs._FakeResolver(home)
            argv = ["--class", "employer-substance", "--root", str(repo)]
            self.assertEqual(self._quiet(cs.main, argv + ["--write-baseline"], resolver=fake, home=home), 0)
            (repo / log_rel).write_text("# log\n", encoding="utf-8")
            (repo / arch_rel).write_text("# archive\n" + planted, encoding="utf-8")
            check = argv + ["--baseline-check", "--staged"]
            git("add", arch_rel)  # archive half only: the index still holds the log's hits
            self.assertEqual(self._quiet(cs.main, check, resolver=fake, home=home), 1)
            git("add", log_rel)  # both halves: a move, not growth
            self.assertEqual(self._quiet(cs.main, check, resolver=fake, home=home), 0)
            (repo / arch_rel).write_text("# archive\n" + planted + (fx / "growth.md").read_text(encoding="utf-8"),
                                         encoding="utf-8")
            git("add", arch_rel)
            self.assertEqual(self._quiet(cs.main, check, resolver=fake, home=home), 1)

    def test_live_baseline_not_exceeded(self):
        # G7a: the committed baseline holds on the live tree (real tables, temp HOME for the cache).
        cs = load("check-secrets")
        if cs._resolver() is None:
            self.skipTest("profile_resolve not importable (pre-T2 tree)")
        with tempfile.TemporaryDirectory() as td:
            rc = self._quiet(cs.main, ["--class", "employer-substance", "--baseline-check"], home=Path(td))
        # Signed overrides allow nothing on a machine that cannot verify them, so say that is the cause.
        why = "employer-substance baseline check failed on the live tree"
        if not load("gate_override")._keygen_bin():
            why += (" — ssh-keygen is missing here, so no signed override can be verified. Install OpenSSH and "
                    "re-run before removing anything")
        self.assertEqual(rc, 0, why)


class TestNightly(unittest.TestCase):
    """H1 sequencer: written-path diffing, phase order, lane matching, scope parsing."""

    def setUp(self):
        self.n = load("nightly")

    def test_written_between_reports_changed_created_and_deleted(self):
        before = {"a": "1", "b": "2", "gone": "3"}
        after = {"a": "1", "b": "9", "new": "4"}
        self.assertEqual(self.n.written_between(before, after), ["b", "gone", "new"])

    def test_phase_order_is_canonical_and_commit_flag_adds_commit(self):
        self.assertEqual(self.n._ordered_phases("verify,rebuild", False), ["rebuild", "verify"])
        self.assertEqual(self.n._ordered_phases("rebuild", True), ["rebuild", "commit"])
        with self.assertRaises(ValueError):
            self.n._ordered_phases("rebuild,bogus", False)

    def test_fixpoint_order_is_declared(self):
        tools = [s["tool"] for s in self.n.PHASES if s["phase"] == "rebuild"]
        self.assertEqual(tools, ["build-registry.py", "build-related.py", "build-registry.py",
                                 "build-trigger-routes.py", "build-area-index.py", "build-history-index.py",
                                 "build-maps.py"])
        rebuild = [s for s in self.n.PHASES if s["phase"] == "rebuild"]
        self.assertTrue(rebuild[2]["fixpoint"])

    def test_lane_matches_only_skill_sources(self):
        m = self.n._lane_matches
        self.assertTrue(m("03-skills/x/SKILL.md"))
        self.assertTrue(m("02-shared-references/trigger-routes.json"))
        self.assertTrue(m("02-shared-references/knowledge-hints.json"))
        self.assertFalse(m("03-skills/skills.registry.json"))
        self.assertFalse(m("06-context/session-log.md"))

    def test_scope_rejects_unknown_and_empty(self):
        for bad in ("bogus", "session:", "range:"):
            with self.assertRaises(ValueError):
                self.n.resolve_scope(bad)
        self.assertIsNone(self.n.resolve_scope("all"))

    def test_session_scope_reads_ledger_and_baseline(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "06-context" / "sessions").mkdir(parents=True)
            (root / "06-context" / "sessions" / "S1.touched").write_text("a.md\n", encoding="utf-8")
            (root / ".workspace" / "state" / "sessions").mkdir(parents=True)
            (root / ".workspace" / "state" / "sessions" / "S1.json").write_text(json.dumps(
                {"schema_version": 1, "porcelain": [{"xy": " M", "path": "old.md", "orig": None}]}),
                encoding="utf-8")
            original = self.n._dirty_now
            self.n._dirty_now = lambda r: {"old.md", "new.md"}
            try:
                scope = self.n.resolve_scope("session:S1", root)
            finally:
                self.n._dirty_now = original
            self.assertEqual(scope, {"a.md", "new.md"})


class TestDispatcherDefer(unittest.TestCase):
    """Verified non-Claude hosts get no dispatcher output; Claude Code payloads proceed.

    Runs the real dispatcher against a temp repo that carries copies of the real
    ws_hook.py, profile_resolve.py and their tables, fed T1's golden payloads."""

    PAYLOADS = TOOLS / "fixtures" / "ws_hook" / "payloads"
    TABLES = ("surfaces.json", "devices.json", "delivery-playbooks/context-remotes.json")

    def _env(self, home):
        drop = ("GIT_", "CLAUDE", "CURSOR", "CODEX", "WS_", "GH_", "VSCODE", "TERM_PROGRAM",
                "GEMINI", "COPILOT", "AI_AGENT")
        env = {k: v for k, v in os.environ.items() if not k.startswith(drop)}
        env.update(HOME=str(home), GIT_CONFIG_NOSYSTEM="1")
        return env

    def _repo(self, td):
        repo = Path(td) / "ws"
        (repo / "09-tools").mkdir(parents=True)
        for mod in ("ws_hook.py", "profile_resolve.py"):
            src = TOOLS / mod
            if not src.is_file():
                self.skipTest(f"{mod} not integrated yet")
            (repo / "09-tools" / mod).write_bytes(src.read_bytes())
        for rel in self.TABLES:
            src = ROOT_DIR / "02-shared-references" / rel
            if src.is_file():
                dst = repo / "02-shared-references" / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(src.read_bytes())
        (repo / ".gitignore").write_text(".workspace/\n.claude/state/\n", encoding="utf-8")
        return repo

    def _run(self, repo, home, event, payload):
        env = self._env(home)
        env["CLAUDE_PROJECT_DIR"] = str(repo)
        return subprocess.run(
            [sys.executable, str(ROOT_DIR / ".claude" / "hooks" / "dispatcher.py"), event],
            input=json.dumps(payload), capture_output=True, text=True, env=env, cwd=str(repo),
            timeout=60)

    def test_foreign_host_payloads_exit_silently(self):
        files = sorted(self.PAYLOADS.glob("cursor.*.json")) + sorted(
            self.PAYLOADS.glob("copilot-vscode.*.json"))
        if not files:
            self.skipTest("T1 golden payloads not present")
        with tempfile.TemporaryDirectory() as td:
            repo, home = self._repo(td), Path(td) / "home"
            home.mkdir()
            subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], check=True,
                           env=self._env(home), capture_output=True)
            for f in files:
                event = f.name.split(".")[1]
                if event not in ("session-start", "user-prompt", "pre-tool", "post-tool",
                                 "stop", "session-end"):
                    continue
                pl = json.loads(f.read_text(encoding="utf-8"))
                if event == "pre-tool":
                    pl = dict(pl, tool_name="mcp__figma__use_figma")
                r = self._run(repo, home, event, pl)
                self.assertEqual(r.returncode, 0, f.name)
                self.assertEqual(r.stdout, "", f"{f.name} produced output")

    def test_claude_code_payload_proceeds(self):
        f = self.PAYLOADS / "claude-code.pre-tool.json"
        if not f.is_file():
            # T1's goldens cover session-start and user-prompt only; T5 ships a pre-tool copy.
            f = TOOLS / "fixtures" / "nightly" / "payloads" / "claude-code.pre-tool.json"
        if not f.is_file():
            self.skipTest("no claude-code pre-tool payload present")
        with tempfile.TemporaryDirectory() as td:
            repo, home = self._repo(td), Path(td) / "home"
            home.mkdir()
            subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], check=True,
                           env=self._env(home), capture_output=True)
            pl = dict(json.loads(f.read_text(encoding="utf-8")), tool_name="mcp__figma__use_figma",
                      session_id="t5-claude-proceeds")
            r = self._run(repo, home, "pre-tool", pl)
            self.assertEqual(r.returncode, 0)
            self.assertIn("permissionDecision", r.stdout)

    def test_unknown_event_exits_zero(self):
        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            r = self._run(Path(td), home, "no-such-event", {})
            self.assertEqual(r.returncode, 0)
            self.assertIn("unknown event", r.stderr)


class TestScopedCommitH1(unittest.TestCase):
    """H1 extensions of TestScopedCommit: written paths ride along, excluded paths never
    stage, sibling worktrees are never cleanup candidates, and intent/* branches never
    auto-commit. Reuses TestScopedCommit's loader (CLAUDE_PROJECT_DIR guard satisfied)."""

    _dispatcher = TestScopedCommit._dispatcher

    class _Git:
        def __init__(self, branch="main"):
            self.calls = []
            self.branch = branch

        def __call__(self, *args, **kwargs):
            self.calls.append(args)
            out = ""
            if args[:2] == ("symbolic-ref", "--short"):
                out = self.branch + "\n"
            return subprocess.CompletedProcess(["git", *args], 0, stdout=out, stderr="")

    def test_stage_adds_written_and_never_excluded(self):
        d = self._dispatcher()
        with tempfile.TemporaryDirectory() as td:
            sessions = Path(td)
            orig = (d.SESSIONS_DIR, d.git)
            d.SESSIONS_DIR, d.git = sessions, self._Git()
            try:
                (sessions / "s1.touched").write_text("03-skills/x/SKILL.md\n", encoding="utf-8")
                mode = d._stage_session_scope(
                    {"session_id": "s1"},
                    extra=["03-skills/y/SKILL.md", "03-skills/skills.registry.json"],
                    exclude={"03-skills/z/SKILL.md", "03-skills/skills.registry.json"})
                self.assertEqual(mode, "scoped")
                added = [c[-1] for c in d.git.calls if c[:3] == ("add", "-A", "--")]
                self.assertIn("03-skills/x/SKILL.md", added)
                self.assertIn("03-skills/y/SKILL.md", added)
                self.assertNotIn("03-skills/skills.registry.json", added)
                resets = [c for c in d.git.calls if c[:1] == ("reset",)]
                self.assertTrue(resets and "03-skills/z/SKILL.md" in resets[-1])
            finally:
                d.SESSIONS_DIR, d.git = orig

    def test_cleanup_never_touches_sibling_intent_worktrees(self):
        d = self._dispatcher()
        with tempfile.TemporaryDirectory() as td:
            ws = Path(td) / "ws"
            (ws / ".claude" / "worktrees" / "n").mkdir(parents=True)
            (Path(td) / "ws.intent-x").mkdir()
            orig = (d.WORKSPACE_ROOT, d.git, d.in_git_repo, d._list_worktrees,
                    d._branch_fully_merged_into_main, d._worktree_keep_reason)
            d.WORKSPACE_ROOT, d.git, d.in_git_repo = ws, self._Git(), (lambda: True)
            d._list_worktrees = lambda: [
                {"path": str(ws), "branch": "refs/heads/main"},
                {"path": str(Path(td) / "ws.intent-x"), "branch": "refs/heads/intent/x"},
                {"path": str(ws / ".claude" / "worktrees" / "n"), "branch": "refs/heads/n"}]
            d._branch_fully_merged_into_main = lambda b: True
            d._worktree_keep_reason = lambda p, e: ("", False)
            try:
                cleaned, _ = d._cleanup_stale_worktrees()
            finally:
                (d.WORKSPACE_ROOT, d.git, d.in_git_repo, d._list_worktrees,
                 d._branch_fully_merged_into_main, d._worktree_keep_reason) = orig
            self.assertEqual(cleaned, ["n"])

    def test_cleanup_keeps_live_dirty_and_locked_worktrees(self):
        """2026-10-14: a fresh session worktree (always merged) was force-removed twice, once
        with an uncommitted edit. Only an idle, clean, unlocked merged worktree may go, and a
        folder that is not its own worktree root is never acted on."""
        import time
        from unittest import mock
        d = self._dispatcher()
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update({"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull})
        with tempfile.TemporaryDirectory() as td:
            ws = Path(td).resolve() / "ws"
            ws.mkdir()

            def g(*args):
                subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=ws,
                               env=env, capture_output=True, timeout=30, check=True)

            g("init", "-q", "-b", "main")
            (ws / "f.txt").write_text("x\n", encoding="utf-8")
            g("add", "f.txt")
            g("commit", "-q", "-m", "init")
            wts = ws / ".claude" / "worktrees"
            for name in ("fresh", "dirty", "locked", "idle"):
                g("worktree", "add", "-q", "-b", name, str(wts / name), "main")
            (wts / "dirty" / "f.txt").write_text("edited\n", encoding="utf-8")
            (wts / "idle" / ".claude" / ".cc-writes").mkdir(parents=True)
            (wts / "idle" / ".claude" / ".cc-writes" / "w").write_text("log\n", encoding="utf-8")
            g("worktree", "lock", str(wts / "locked"))
            ghost = wts / "ghost"
            ghost.mkdir()
            old = time.time() - 7 * 24 * 3600
            for name in ("dirty", "locked", "idle"):
                tree, admin = wts / name, ws / ".git" / "worktrees" / name
                for p in (tree, tree / ".claude" / ".cc-writes", admin, admin / "index",
                          admin / "HEAD", admin / "logs" / "HEAD"):
                    if p.exists():
                        os.utime(p, (old, old))
            listed = d._list_worktrees
            orig = (d.WORKSPACE_ROOT, d._list_worktrees)
            d.WORKSPACE_ROOT = ws
            d._list_worktrees = lambda: listed() + [{"path": str(ghost), "branch": "refs/heads/main"}]
            try:
                with mock.patch.dict(os.environ, env, clear=True):
                    cleaned, skipped = d._cleanup_stale_worktrees()
            finally:
                d.WORKSPACE_ROOT, d._list_worktrees = orig
            self.assertEqual(cleaned, ["idle"])
            self.assertFalse((wts / "idle").exists())
            self.assertEqual((wts / "dirty" / "f.txt").read_text(encoding="utf-8"), "edited\n")
            for name in ("fresh", "locked"):
                self.assertTrue((wts / name / "f.txt").exists(), name)
                self.assertFalse(any(s.startswith(f"{wts / name}:") for s in skipped), skipped)
            self.assertEqual(len(skipped), 2, skipped)
            said = [s.replace("\\", "/") for s in skipped]  # git prints forward slashes on every OS
            self.assertTrue(any(s.startswith(f"{(wts / 'dirty').as_posix()}: 1 uncommitted change(s)") for s in said), said)
            self.assertTrue(any(s.startswith(f"{ghost.as_posix()}: not its own worktree root") for s in said), said)
            self.assertTrue(ghost.is_dir())

    def test_session_end_on_intent_branch_never_commits(self):
        d = self._dispatcher()
        orig = (d.git, d.in_git_repo)
        d.git, d.in_git_repo = self._Git(branch="intent/x"), (lambda: True)
        try:
            d.handle_session_end({"session_id": "s1"})
            self.assertFalse(any(c[:1] in (("commit",), ("push",), ("add",)) for c in d.git.calls))
        finally:
            d.git, d.in_git_repo = orig


class TestUserSkillWrappers(unittest.TestCase):
    """H20: --install-user-skills, end to end against THIS checkout into a temp HOME: every workflow gets a
    <=10-line pointer at ~/.agents/skills/<name>/SKILL.md naming its absolute 03-skills home, a re-run is a
    no-op, and uninstall leaves no wrapper behind. The refusal and byte-exact cases run in installers.py
    --self-test (TestUserSkillWrappers there)."""

    def test_install_into_a_temp_home(self):
        import contextlib
        import io
        inst = load("00-bootstrap/doctor/installers.py")
        bl = load("build-local-skill-plugin")
        with tempfile.TemporaryDirectory() as td:
            home = Path(td) / "home"
            home.mkdir()
            kw = dict(home=home, repo=ROOT_DIR, agent_check=lambda: dict(inst.HUMAN),
                      isatty={"stdin": True, "stdout": True}, confirm=lambda _p: "y",
                      which=lambda _n: None, app_exists=lambda _p: False)
            def go(action):
                out, err = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    return inst.run("user-skills", action, **kw), out.getvalue() + err.getvalue()
            rc, log = go("install")
            self.assertEqual(rc, 0, log)
            for name in bl.WORKFLOWS:
                text = (home / ".agents/skills" / name / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn(str(ROOT_DIR.resolve() / "03-skills" / name / "SKILL.md"), text)
                self.assertLessEqual(len(text.splitlines()), 10)
            if os.name == "nt":
                self.skipTest("a re-install is not yet a no-op on Windows; the installer's Windows path is not built")
            self.assertEqual(go("install")[0], 3)
            rc, log = go("uninstall")
            self.assertEqual(rc, 0, log)
            self.assertEqual(list((home / ".agents/skills").rglob("SKILL.md")), [])


class TestBackupProjects(unittest.TestCase):
    """backup-projects.py: discovery (leaf vs container), the personal-only wall, secret and size
    blockers, private by default, the human-only apply with a stub gh, and the existing-repo skip."""

    @classmethod
    def setUpClass(cls):
        cls.m = load("backup-projects")

    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.tmp = Path(self._td.name)
        self.tables, self.root = self.m.build_fixture(self.tmp)
        self.env, self.log = self.m.stub_env(self.tmp, existing="pat-sample/design-ideas")

    def tearDown(self):
        self.m._HUMAN_OVERRIDE = None
        self._td.cleanup()

    def _plan(self, public=(), host=None):
        return self.m.plan(self.root, public=list(public), tables_root=self.tables,
                           hostname=host or self.m.PERSONAL_HOST, env=self.env)

    def _apply(self, p, only, human):
        self.m._HUMAN_OVERRIDE = human
        lines = []
        rc = self.m.apply(p, only=only, ask=lambda _q: "y", env=self.env, tables_root=self.tables,
                          hostname=self.m.PERSONAL_HOST, out=lines.append)
        calls = self.log.read_text(encoding="utf-8").splitlines() if self.log.exists() else []
        return rc, lines, calls

    def test_self_test(self):
        self.assertEqual(self.m.self_test(), 0)

    def test_candidate_skip_and_blocked_lists(self):
        before = sorted(str(x) for x in self.root.rglob("*"))
        p = self._plan()
        ready = sorted(e["rel"] for e in p["candidates"] if not e["blockers"])
        blocked = {e["rel"]: " ".join(e["blockers"]) for e in p["candidates"] if e["blockers"]}
        skipped = {s["rel"]: s["reason"] for s in p["skipped"]}
        self.assertEqual(ready, ["Design Ideas", "leaf-notes", "mixed/sketches", "public-leak"])
        self.assertEqual(sorted(blocked), ["big-assets", "keys-in-text", "router-backup", "with-env"])
        self.assertIn("secret-shaped file .env", blocked["with-env"])
        self.assertIn("over 50 MB", blocked["big-assets"])
        self.assertIn("aws-access-key", blocked["keys-in-text"])
        self.assertEqual(sorted(skipped), ["acme-notes", "clientwork/drafts"])
        self.assertIn("employer glob", skipped["acme-notes"])
        self.assertIn("employer owner", skipped["clientwork/drafts"])
        seen = [e["rel"] for e in p["candidates"]] + list(skipped)
        for bad in ("inrepo", "inrepo/sub", "mixed", "mixed/tool-repo", "node_modules", ".hidden", "clientwork"):
            self.assertNotIn(bad, seen)
        self.assertTrue(all(e["visibility"] == "private" for e in p["candidates"]))
        self.assertEqual(sorted(str(x) for x in self.root.rglob("*")), before, "the dry run wrote something")

    def test_public_scan_and_employer_device(self):
        p = self._plan(public=["public-leak", "leaf-notes"])
        c = {e["rel"]: e for e in p["candidates"]}
        self.assertTrue(any("employer substance" in b for b in c["public-leak"]["blockers"]))
        self.assertEqual(c["leaf-notes"]["visibility"], "public")
        self.assertEqual(c["mixed/sketches"]["visibility"], "private")
        pe = self._plan(host=self.m.EMPLOYER_HOST)
        self.assertEqual(pe["candidates"], [])
        self.assertTrue(all("not personal" in s["reason"] for s in pe["skipped"]))

    def test_apply_refuses_under_agent_verdict(self):
        rc, lines, calls = self._apply(self._plan(), [], human=False)
        self.assertEqual(rc, 4)
        self.assertIn("REFUSED", lines[0])
        self.assertEqual(calls, [])
        self.assertFalse((self.root / "leaf-notes" / ".git").exists())

    def test_apply_with_stub_gh(self):
        p = self._plan(public=["leaf-notes"])
        rc, lines, calls = self._apply(p, ["leaf-notes", "mixed/sketches", "Design Ideas", "with-env"], human=True)
        self.assertEqual(rc, 0, lines)
        creates = [c for c in calls if c.startswith("repo create")]
        self.assertEqual(sorted(c.split()[2:4] for c in creates),
                         [["pat-sample/leaf-notes", "--public"], ["pat-sample/sketches", "--private"]])
        self.assertTrue(all(c.endswith("--push") and "--source" in c for c in creates))
        self.assertTrue(any("already exists" in ln for ln in lines))
        self.assertFalse((self.root / "Design Ideas" / ".git").exists())
        self.assertFalse((self.root / "with-env" / ".git").exists())
        self.assertTrue((self.root / "leaf-notes" / ".git").is_dir())
        self.assertNotIn("leaf-notes", [e["rel"] for e in self._plan()["candidates"]])


class TestSkillHomes(unittest.TestCase):
    """H20 / D15: every workflow has one 03-skills home; the tracked .claude/.agents copies are
    generated pointer wrappers (no drift, at most 10 lines); nothing hand-made sits under those
    roots unless the allowlist gives a reason. The self-test runs every mode in a temp HOME."""

    @classmethod
    def setUpClass(cls):
        cls.b = load("build-local-skill-plugin")

    def test_live_tree_has_no_drift(self):
        self.assertEqual(self.b.check(ROOT_DIR), [])

    def test_every_workflow_has_a_home(self):
        for name in self.b.WORKFLOWS:
            with self.subTest(name=name):
                self.assertTrue((ROOT_DIR / "03-skills" / name / "SKILL.md").is_file())

    def test_hubs_and_workflows_are_disjoint(self):
        self.assertFalse(set(self.b.HUBS) & set(self.b.WORKFLOWS))

    def test_self_test_passes(self):
        r = subprocess.run([sys.executable, str(TOOLS / "build-local-skill-plugin.py"), "--self-test"],
                           capture_output=True, text=True, timeout=300)
        self.assertEqual(r.returncode, 0, r.stdout[-2000:] + r.stderr[-1000:])

    def test_no_args_is_help_only(self):
        with tempfile.TemporaryDirectory() as home:
            r = subprocess.run([sys.executable, str(TOOLS / "build-local-skill-plugin.py")],
                               capture_output=True, text=True, timeout=60, env={**os.environ, "HOME": home})
            self.assertEqual(r.returncode, 0)
            self.assertIn("--user", r.stdout)
            self.assertEqual(list(Path(home).iterdir()), [])


class TestRuleOfThree(unittest.TestCase):
    """H14: the rule-of-three instance log and growth check. The v1.0 cases, an unknown surface id,
    grandfathered debt against new growth, and the add CLI stamping surface from detect_surface."""

    @classmethod
    def setUpClass(cls):
        cls.r3 = load("rule_of_three")

    GIT_ENV = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
               "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}

    def _git(self, root, *args):
        env = {**os.environ, **self.GIT_ENV, "HOME": str(root.parent), "GIT_CONFIG_GLOBAL": os.devnull}
        return subprocess.run(["git", "-c", "core.hooksPath=/dev/null", *args], cwd=root, env=env,
                              capture_output=True, text=True, timeout=30, check=True).stdout.strip()

    def _repo(self, td):
        root = Path(td) / "repo"
        (root / "02-shared-references").mkdir(parents=True)
        (root / "06-context").mkdir()
        (root / "09-tools").mkdir()
        for rel in (self.r3.SURFACES_REL, self.r3.DEVICES_REL):
            (root / rel).write_text((ROOT_DIR / rel).read_text(encoding="utf-8"), encoding="utf-8")
        (root / "09-tools" / "fix.py").write_text("x = 1\n", encoding="utf-8")
        (root / "06-context" / "session-log.md").write_text("# log\n", encoding="utf-8")
        (root / ".gitignore").write_text("local.md\n", encoding="utf-8")
        (root / "local.md").write_text("ignored\n", encoding="utf-8")
        self._git(root, "init", "-q", "-b", "main")
        self._git(root, "add", "-A")
        self._git(root, "commit", "-q", "-m", "seed")
        return root, self._git(root, "rev-parse", "HEAD")

    @staticmethod
    def row(ref, surface="claude-code", target=None, pattern="same-fix", family="claude"):
        r = {"ts": "2026-01-01T00:00:00Z", "pattern": pattern, "instance_ref": ref, "surface": surface,
             "family": family, "device": "unknown"}
        if target:
            r["target"] = target
        return json.dumps(r)

    def ctx(self, rows, baseline=None, prev=None, hubs=None, frameworks=None, detectors=(), resolve=None):
        known = {"aaaaaaa", "bbbbbbb", "ccccccc", "09-tools/fix.py", "03-skills/new/SKILL.md"}
        return {"rows": list(enumerate(rows, 1)), "surfaces": {"claude-code", "cursor", "codex"},
                "families": {"claude", "cursor", "codex"}, "devices": {"unknown"},
                "resolve": resolve or (lambda ref: None if ref in known else "dangling"),
                "baseline": self.r3.empty_baseline() if baseline is None else baseline,
                "base_baseline": prev, "base_ref": "HEAD", "hubs": hubs or {},
                "hub_detectors": set(detectors), "frameworks": frameworks or {}}

    HUB = {"new": {"path": "03-skills/new/SKILL.md", "tier": "hub", "rigor_role": None}}

    def fails(self, ctx):
        return self.r3.evaluate(ctx)["failures"]

    # v1.0 cases
    def test_new_hub_with_fewer_than_three_rows_fails(self):
        rows = [self.row(x, target="03-skills/new/SKILL.md") for x in ("aaaaaaa", "bbbbbbb")]
        self.assertTrue(any("new hub new" in f for f in self.fails(self.ctx(rows, hubs=self.HUB))))

    def test_three_resolvable_rows_pass(self):
        rows = [self.row(x, target="03-skills/new/SKILL.md") for x in ("aaaaaaa", "bbbbbbb", "ccccccc")]
        self.assertEqual(self.fails(self.ctx(rows, hubs=self.HUB)), [])

    def test_command_hub_with_detector_row_passes(self):
        hubs = {"new": {**self.HUB["new"], "rigor_role": "command-hub"}}
        self.assertEqual(self.fails(self.ctx([], hubs=hubs, detectors=["new"])), [])
        self.assertTrue(self.fails(self.ctx([], hubs=hubs, detectors=[])))

    def test_dangling_sha_and_session_log_anchor_fail(self):
        with tempfile.TemporaryDirectory() as td:
            root, head = self._repo(td)
            res = self.r3.make_resolver(root)
            self.assertIsNone(res(head))
            self.assertIsNone(res(head[:7]))
            self.assertIsNone(res("09-tools/fix.py"))
            self.assertIsNotNone(res("0123456789abcdef0123456789abcdef01234567"))
            self.assertIsNotNone(res("06-context/session-log.md"))
            self.assertIsNotNone(res("09-tools/fix.py#L1"))
            self.assertIsNotNone(res("local.md"), "a gitignored file is not clone-visible")
            self.assertIsNotNone(res("../outside.md"))
            ctx = self.ctx([self.row("0123456789abcdef0123456789abcdef01234567")], resolve=res)
            self.assertTrue(any("does not resolve" in f for f in self.fails(ctx)))

    def test_baseline_that_grew_fails(self):
        grown = {"hubs": ["new"], "frameworks": [], "unresolved_patterns": []}
        self.assertTrue(any("baseline grew" in f for f in self.fails(
            self.ctx([], grown, prev=self.r3.empty_baseline(), hubs=self.HUB))))
        self.assertEqual(self.fails(self.ctx([], grown, prev=grown, hubs=self.HUB)), [])

    def test_new_framework_needs_three_consumers(self):
        self.assertTrue(self.fails(self.ctx([], frameworks={"01-frameworks/99-x.md": 2})))
        self.assertEqual(self.fails(self.ctx([], frameworks={"01-frameworks/99-x.md": 3})), [])

    def test_framework_consumers_count_paths_and_wikilinks(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "01-frameworks").mkdir()
            (root / "01-frameworks" / "99-x.md").write_text("[[99-x]] self\n", encoding="utf-8")
            (root / "01-frameworks" / "98-y.md").write_text("see [[99-x|X]]\n", encoding="utf-8")
            for i, body in enumerate(("uses 01-frameworks/99-x.md", "[[99-x]]", "[[99-xyz]] only")):
                d = root / "03-skills" / f"s{i}"
                d.mkdir(parents=True)
                (d / "SKILL.md").write_text(body + "\n", encoding="utf-8")
            self.assertEqual(self.r3.framework_consumers(root, "01-frameworks/99-x.md"), 3)

    # W3-2 additions
    def test_unknown_surface_id_fails(self):
        f = self.fails(self.ctx([self.row("aaaaaaa", surface="unknown")]))
        self.assertTrue(any("surface 'unknown' is not a surfaces.json id" in x for x in f))

    def test_bad_rows_fail(self):
        bad = ["not json", json.dumps({"pattern": "x"}),
               json.dumps({**json.loads(self.row("aaaaaaa")), "extra": 1}),
               json.dumps({**json.loads(self.row("aaaaaaa")), "ts": "yesterday"})]
        for i, raw in enumerate(bad):
            with self.subTest(i=i):
                self.assertTrue(self.fails(self.ctx([raw])))
        dup = [self.row("aaaaaaa"), self.row("aaaaaaa")]
        self.assertTrue(any("duplicate" in f for f in self.fails(self.ctx(dup))))

    def test_existing_debt_passes_new_growth_fails(self):
        three = [self.row(x) for x in ("aaaaaaa", "bbbbbbb", "ccccccc")]
        debt = {"hubs": [], "frameworks": [], "unresolved_patterns": ["same-fix"]}
        self.assertTrue(any("no resolution" in f for f in self.fails(self.ctx(three))))
        self.assertEqual(self.fails(self.ctx(three, debt, prev=debt)), [])
        self.assertTrue(any("baseline grew" in f for f in self.fails(
            self.ctx(three, debt, prev=self.r3.empty_baseline()))), "grandfathering new debt is growth")
        two = three[:2]
        self.assertEqual(self.fails(self.ctx(two)), [], "two instances are only watched")
        resolved = two + [self.row("ccccccc", target="09-tools/fix.py")]
        self.assertEqual(self.fails(self.ctx(resolved)), [])

    def test_next_baseline_only_shrinks(self):
        c = self.ctx([], baseline={"hubs": ["old"], "frameworks": [], "unresolved_patterns": []},
                     hubs={**self.HUB, "old": self.HUB["new"]})
        nb = self.r3.next_baseline(c, self.r3.evaluate(c))
        self.assertEqual(nb["hubs"], ["old"])

    @staticmethod
    def _args():
        return argparse_namespace(pattern="same-fix", evidence="09-tools/fix.py", target=None, note=None,
                                  print=False)

    def test_cli_stamps_surface_from_detect_surface(self):
        with tempfile.TemporaryDirectory() as td:
            root, _ = self._repo(td)
            stamp = {"surface": "cursor", "family": "cursor", "device": "unknown"}
            self.assertEqual(self.r3.cmd_add(self._args(), root, detect=lambda _r: stamp), 0)
            rows = [json.loads(ln) for ln in (root / self.r3.LOG_REL).read_text().splitlines()]
            self.assertEqual((rows[0]["surface"], rows[0]["family"]), ("cursor", "cursor"))
            self.assertRegex(rows[0]["ts"], self.r3.TS_RE.pattern)
            self.assertEqual(self.r3.cmd_add(self._args(), root, detect=lambda _r: stamp), 1, "duplicate")
            unknown = {"surface": "unknown", "family": "unknown", "device": "unknown"}
            args = argparse_namespace(pattern="other-fix", evidence="09-tools/fix.py", target=None,
                                      note=None, print=False)
            self.assertEqual(self.r3.cmd_add(args, root, detect=lambda _r: unknown), 1)
            self.assertEqual(len((root / self.r3.LOG_REL).read_text().splitlines()), 1)

    def test_default_detect_is_profile_resolve_detect_surface(self):
        pr = load("profile_resolve")
        det = pr.detect_surface(root=ROOT_DIR)
        got = self.r3._detect(ROOT_DIR)
        self.assertEqual(got["surface"], det.get("acting_host") or "unknown")
        self.assertEqual(got["family"], det.get("family") or "unknown")

    def test_live_log_and_baseline_pass(self):
        res = self.r3.check(ROOT_DIR, env={})
        self.assertEqual(res["failures"], [])
        self.assertGreater(res["rows"], 0)


class TestVocabClosed(unittest.TestCase):
    """vocab.closed (omnigraph Phase 0): a project status outside the one list warns."""

    def plant(self, root: Path) -> list[dict]:
        cases = json.loads((TOOLS / "fixtures" / "vocab_closed" / "cases.json").read_text(encoding="utf-8"))
        for case in cases:
            path = root / case["path"]
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(case["text"], encoding="utf-8")
        return cases

    def test_each_planted_status_is_judged_as_its_case_says(self):
        vv = load("validate-vocab")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            cases = self.plant(root)
            warns, mix, n = vv.check(root)
            self.assertEqual(n, sum(1 for c in cases if c["checked"]), warns)
            for case in cases:
                hit = any(f": {case['path']}: " in w for w in warns)
                self.assertEqual(hit, case["warns"], (case["path"], warns))
            self.assertTrue(all(w.startswith("vocab.closed: ") for w in warns), warns)
            self.assertEqual(mix["project:Implementing"], 1, mix)

    def test_a_clean_tree_is_quiet(self):
        vv = load("validate-vocab")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            readme = root / "07-projects" / "01-a" / "README.md"
            readme.parent.mkdir(parents=True)
            for status in vv.VOCAB["project"]:
                readme.write_text(f"---\ntype: project\nstatus: {status}\n---\n", encoding="utf-8")
                self.assertEqual(vv.check(root)[0], [], status)


class TestProjectDocsCheck(unittest.TestCase):
    """Doc-pack gates (02-shared-references/doc-pack-standard.md)."""

    def setUp(self):
        self.m = load("project-docs-check")
        self.fx = TOOLS / "fixtures" / "project_docs"

    def test_complete_reaches_g4(self):
        rep = self.m.check(self.fx / "complete")
        self.assertEqual(rep.reached(), "G4", rep.findings)

    def test_out_of_order_phase_blocks_g3(self):
        rep = self.m.check(self.fx / "out-of-order")
        self.assertEqual(rep.reached(), "G2")
        self.assertTrue(any("not done" in f["msg"] for f in rep.findings if f["gate"] == "G3"))

    def test_fresh_init_is_nondestructive_and_stops_at_g0(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d / "TRD.md").write_text("# mine\n", encoding="utf-8")
            a = argparse_namespace(dir=td, kind="app", flags="ui,ai", readiness_only=False, allow_employer=True)
            self.assertEqual(self.m.cmd_init(a), 0)
            self.assertEqual((d / "TRD.md").read_text(encoding="utf-8"), "# mine\n")
            self.assertTrue((d / "APP_FLOW.md").exists())
            (d / "PROJECT.md").write_text("## Project intent\n", encoding="utf-8")
            self.assertEqual(self.m.check(d).reached(), "G0")

    def test_stage_tables_derive_status_and_deps(self):
        rep = self.m.check(self.fx / "staged")
        ph = {p["id"]: p for p in rep.facts["phases"]}
        self.assertTrue(ph["S1"]["status"].startswith("done"))
        self.assertTrue(ph["S2"]["status"].startswith("active"))
        self.assertTrue(ph["S3"]["status"].startswith("planned"))
        self.assertEqual(ph["S3"]["deps"], ["S2"])
        self.assertTrue(any("asks:" in f["msg"] for f in rep.findings))
        self.assertEqual(rep.reached(), "G4", rep.findings)

    def test_adopt_baseline_ratchet(self):
        import shutil
        with tempfile.TemporaryDirectory() as td:
            d = Path(td) / "proj"
            shutil.copytree(self.fx / "out-of-order", d)
            (d / "DOC-PACK.md").unlink()
            a = argparse_namespace(dir=str(d), kind="service", flags="accounts,deployed", from_map=None,
                                   map_key=None, phase_pattern=None, allow_employer=True)
            self.assertEqual(self.m.cmd_adopt(a), 0)
            g = dict(dir=str(d), require=None, json=False, infer=False, ratchet=True, update_baseline=False)
            self.assertEqual(self.m.cmd_gate(argparse_namespace(**g)), 0)  # old gaps are debt
            plan = d / "IMPLEMENTATION_PLAN.md"
            plan.write_text(plan.read_text(encoding="utf-8").replace(
                "## Out of scope", "## Phase 2 — New work\nStatus: planned\n\n## Out of scope"), encoding="utf-8")
            self.assertEqual(self.m.cmd_gate(argparse_namespace(**g)), 1)  # new phase without exits fails

    def test_catalog_ids_unique_and_blockers_marked(self):
        items = self.m.load_catalog()["items"]
        ids = [i["id"] for i in items]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue({i["id"]: i for i in items}["PR-SEC-03"]["blocker"])


def argparse_namespace(**kw):
    import argparse
    return argparse.Namespace(**kw)


def main(argv: list) -> int:
    strict = "--strict-skips" in argv
    names = [a for a in argv if a != "--strict-skips"]
    module = sys.modules[__name__]
    loader = unittest.defaultTestLoader
    if names:
        unknown = [n for n in names if not isinstance(getattr(module, n, None), type)
                   or not issubclass(getattr(module, n), unittest.TestCase)]
        if unknown:
            print(f"test-validators: unknown test class(es): {', '.join(unknown)}", file=sys.stderr)
            return 2
        suite = unittest.TestSuite(loader.loadTestsFromTestCase(getattr(module, n)) for n in names)
    else:
        suite = loader.loadTestsFromModule(module)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        return 1
    if win_compat.is_windows() and result.skipped:
        win_compat.report_skip(f"{len(result.skipped)} test(s) could not run on this machine; each reason is above")
        return win_compat.SKIP_EXIT
    if strict and result.skipped:
        print(f"test-validators: {len(result.skipped)} skip(s) under --strict-skips", file=sys.stderr)
        return 3
    return 0



class TestCapabilityTrial(unittest.TestCase):
    """capability-trial.py: a trial's evidence is measured by the tool, never typed; a pilot has
    documented claims, a role and a deadline; the registry's `status` field is a closed set."""

    @classmethod
    def setUpClass(cls):
        cls.ct = load("capability-trial")

    def test_self_test(self):
        self.assertEqual(self.ct.self_test(), 0)

    def test_live_register_and_ledger_valid(self):
        self.assertEqual(self.ct.check(ROOT_DIR)["failures"], [])

    def test_registry_status_is_a_closed_set(self):
        vc = load("validate-capabilities")
        cap = {"kind": "cli", "provides": "p", "detect": {}, "install": {}, "fallback": "degrade", "powers": []}
        errors, _ = vc.check_contract({"x": dict(cap, status="trialing")}, {}, "x")
        self.assertTrue(any("status" in e for e in errors), errors)
        self.assertEqual(vc.check_contract({"x": dict(cap, status="pilot")}, {}, "x")[0], [])
        self.assertEqual(vc.check_contract({"x": cap}, {}, "x")[0], [])  # absent means adopted

    def test_gate_exit_codes_feed_the_change_ledger(self):
        # change-ledger's `check` test reads only the exit code: 0 holds, anything else is an ask.
        trial = {"role": "producer", "serves": ["realtime"], "claims": [{"id": "c", "probe": {}}]}
        self.assertEqual(self.ct.evaluate(trial, [])[1], 2)  # no evidence is never a pass


class TestGitignoreSecretFiles(unittest.TestCase):
    """.gitignore tracks whole folders with `!dir/**`, so a key file dropped inside one is picked up
    by the next `git add`. The deny list at the end of .gitignore must win over every allow rule
    (security audit 2026-11-29, finding F6)."""

    SECRET = ["03-skills/x/.env", "06-context/.env.local", ".claude/.env", "07-projects/03-omni/.env",
              "03-skills/x/key.pem", "02-shared-references/id_rsa", "02-shared-references/id_ed25519",
              "09-tools/credentials.json", "03-skills/x/cert.p12", "04-preferences/.netrc"]
    KEPT = ["03-skills/x/.env.example", "AGENTS.md", "09-tools/check-secrets.py"]

    def _ignored(self, rel: str) -> bool:
        r = subprocess.run(["git", "-C", str(ROOT_DIR), "check-ignore", "-q", "--no-index", rel],
                           capture_output=True)
        return r.returncode == 0

    def test_secret_files_are_ignored_in_tracked_folders(self):
        missed = [p for p in self.SECRET if not self._ignored(p)]
        self.assertEqual(missed, [], "secret-looking files that a `git add` would pick up")

    def test_examples_and_tracked_files_are_not_ignored(self):
        self.assertEqual([p for p in self.KEPT if self._ignored(p)], [])

if __name__ == "__main__":
    _windows_test_guard()
    sys.exit(main(sys.argv[1:]))
