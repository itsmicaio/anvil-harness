import concurrent.futures
import json
import os
import re
import shutil
import struct
import subprocess
import tempfile
import time
import unittest
from collections import Counter
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
LAUNCHER = KIT / "trial-launch"
GV = ["uv@0.14.0", "pipx:graphifyy[extras=mcp]@0.9.135"]
UUID = re.compile(r"^[0-9a-f]{8}-([0-9a-f]{4}-){3}[0-9a-f]{12}$")
LEDGER_KEYS = ["ts", "session_id", "cwd", "key", "head", "graph_sha", "arm"]
HOLDOUT, GRAPHIFY, SCOUT = 0, 20, 60

FAKE_HEADROOM = """#!/bin/zsh -f
print -rN -- "$@" > "$FAKE_ARGV"
"""

FAKE_MISE = """#!/bin/zsh -f
print -r -- "$* GRAPHIFY_OUT=$GRAPHIFY_OUT" >> "$FAKE_MISE_LOG"
sleep ${FAKE_SLEEP:-0}
[[ -n $FAKE_FAIL ]] && exit 1
if [[ "$*" == *" extract "* ]]; then
  mkdir -p "${@[-1]}/graphify-out"
  print '{}' > "${@[-1]}/graphify-out/graph.json"
fi
"""


class LauncherCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(os.path.realpath(tempfile.mkdtemp()))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.kit = self.tmp / "kit"
        self.graphs = self.tmp / "graphs"
        self.projects = self.tmp / "projects"
        self.argv_file = self.tmp / "argv"
        self.mise_log = self.tmp / "mise.log"
        self.random = self.tmp / "random"
        (self.kit / "agents").mkdir(parents=True)
        for name in ("trial.json", "steering.txt", "agents/scout-graph.json"):
            shutil.copy(KIT / name, self.kit / name)
        self.headroom = self.script("headroom", FAKE_HEADROOM)
        self.mise = self.script("mise", FAKE_MISE)
        self.repo = self.make_repo("my.repo", files=50)
        self.draw(GRAPHIFY)

    def script(self, name, body):
        file = self.tmp / name
        file.write_text(body)
        file.chmod(0o755)
        return file

    def git(self, repo, *args):
        return subprocess.run(
            ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *args],
            check=True, capture_output=True, text=True,
        ).stdout.strip()

    def make_repo(self, name, files):
        repo = self.tmp / name
        (repo / "src").mkdir(parents=True)
        for i in range(files):
            (repo / "src" / f"f{i}.py").write_text("x = 1\n")
        (repo / "README.md").write_text("docs\n")
        self.git(repo, "init", "-q")
        self.git(repo, "add", "-A")
        self.git(repo, "commit", "-qm", "init")
        return repo

    def draw(self, number):
        self.random.write_bytes(struct.pack("<I", number))

    def env(self, **extra):
        env = {k: v for k, v in os.environ.items()
               if k not in ("GRAPHIFY_TRIAL", "CLAUDE_CONFIG_DIR")}
        env.update(
            TRIAL_HEADROOM=str(self.headroom), TRIAL_MISE=str(self.mise),
            TRIAL_GRAPH_ROOT=str(self.graphs), TRIAL_W=str(self.kit),
            TRIAL_PROJECTS=str(self.projects), TRIAL_RANDOM=str(self.random),
            FAKE_ARGV=str(self.argv_file), FAKE_MISE_LOG=str(self.mise_log),
        )
        env.update(extra)
        return env

    def run_launcher(self, *args, cwd=None, **env):
        self.argv_file.unlink(missing_ok=True)
        return subprocess.run(
            ["/bin/zsh", "-f", str(LAUNCHER), *args], cwd=cwd or self.repo,
            env=self.env(**env), capture_output=True, text=True, timeout=60,
        )

    def launch(self, *args, **kwargs):
        result = self.run_launcher(*args, **kwargs)
        self.assertEqual(result.returncode, 0, result.stderr)
        argv = self.argv_file.read_text().split("\0")[:-1]
        self.assertEqual(argv[:2], ["wrap", "claude"], result.stderr)
        return argv[2:]

    def ledger(self):
        file = self.kit / "ledger.jsonl"
        if not file.exists():
            return []
        return [json.loads(line) for line in file.read_text().splitlines()]

    def key(self, repo=None):
        return str((repo or self.repo) / ".git").replace("/", "-").replace(".", "-")

    def graph(self):
        return self.graphs / self.key()

    def head(self, repo=None):
        return self.git(repo or self.repo, "rev-parse", "HEAD")

    def mise_calls(self):
        return self.mise_log.read_text().splitlines() if self.mise_log.exists() else []

    def wait_unlocked(self):
        lock = Path(f"{self.graph()}.lock")
        for _ in range(100):
            if not lock.exists():
                return
            time.sleep(0.1)
        self.fail("lock was not released")

    def graph_flags(self, flags, scout=False):
        steering = (self.kit / "steering.txt").read_text().rstrip("\n")
        trial = json.loads((self.kit / "trial.json").read_text())
        config = self.kit / "mcp" / f"{self.key()}.json"
        expected = [
            f"--mcp-config={config}",
            f"--append-system-prompt={steering}",
            "--allowedTools=" + ",".join(f"mcp__graphify__{n}" for n in trial["mcp_tools_allowed"]),
            "--disallowedTools=mcp__graphify__list_prs,mcp__graphify__get_pr_impact,"
            "mcp__graphify__triage_prs",
        ]
        self.assertEqual(sorted(trial["mcp_tools_excluded"]),
                         ["get_pr_impact", "list_prs", "triage_prs"])
        self.assertEqual(flags[:4], expected)
        if scout:
            self.assertEqual(len(flags), 5)
            self.assertTrue(flags[4].startswith("--agents={"))
            self.assertNotIn("\n", flags[4])
            self.assertEqual(
                json.loads(flags[4].removeprefix("--agents=")),
                json.loads((self.kit / "agents/scout-graph.json").read_text()),
            )
        else:
            self.assertEqual(len(flags), 4)

    def session_id(self, flag):
        self.assertTrue(flag.startswith("--session-id="), flag)
        value = flag.removeprefix("--session-id=")
        self.assertRegex(value, UUID)
        return value


class Arms(LauncherCase):
    def test_graphify_arm(self):
        argv = self.launch("--model", "opus", "fix the bug")
        self.assertEqual(argv[:3], ["--model", "opus", "fix the bug"])
        session = self.session_id(argv[3])
        self.graph_flags(argv[4:])
        config = json.loads((self.kit / "mcp" / f"{self.key()}.json").read_text())
        self.assertEqual(config, {"mcpServers": {"graphify": {
            "command": str(self.mise),
            "args": ["exec", *GV, "--", "graphify-mcp",
                     str(self.graph() / "graphify-out/graph.json")],
        }}})
        [line] = self.ledger()
        self.assertEqual(list(line), LEDGER_KEYS)
        self.assertRegex(line["ts"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
        self.assertEqual(
            {k: line[k] for k in LEDGER_KEYS[1:]},
            {"session_id": session, "cwd": str(self.repo), "key": self.key(),
             "head": self.head(), "graph_sha": self.head(), "arm": "graphify"},
        )

    def test_first_build_writes_ready_and_releases_lock(self):
        self.launch()
        self.wait_unlocked()
        self.assertEqual((self.graph() / ".ready").read_text().strip(), self.head())
        self.assertTrue((self.graph() / "graphify-out/graph.json").is_file())
        self.assertEqual(list(self.graphs.glob("*.tmp.*")), [])
        [call] = self.mise_calls()
        self.assertTrue(call.startswith(
            f"exec {GV[0]} {GV[1]} -- graphify extract {self.repo} --code-only --out "))

    def test_graphify_scout_arm(self):
        self.draw(SCOUT)
        argv = self.launch("hi")
        self.assertEqual(argv[0], "hi")
        self.session_id(argv[1])
        self.graph_flags(argv[2:], scout=True)
        self.assertEqual(self.ledger()[0]["arm"], "graphify+scout")

    def test_holdout_gets_only_session_id(self):
        self.draw(HOLDOUT)
        argv = self.launch("hi")
        self.assertEqual(len(argv), 2)
        self.session_id(argv[1])
        self.assertEqual(self.ledger()[0]["arm"], "holdout")

    def test_forced_arm_skips_the_draw(self):
        self.draw(HOLDOUT)
        self.launch("hi", TRIAL_FORCE_ARM="graphify+scout")
        self.assertEqual(self.ledger()[0]["arm"], "graphify+scout")

    def test_arm_boundaries(self):
        for number, arm in ((0, "holdout"), (19, "holdout"), (20, "graphify"),
                            (59, "graphify"), (60, "graphify+scout"),
                            (99, "graphify+scout"), (4294967200, "holdout")):
            with self.subTest(number=number):
                self.draw(number)
                self.assertEqual(self.run_launcher("--draw-only").stdout, arm + "\n")
        self.assertEqual(self.ledger(), [])

    def test_draw_distribution(self):
        env = self.env(TRIAL_RANDOM="/dev/urandom")

        def one(_):
            return subprocess.run(
                ["/bin/zsh", "-f", str(LAUNCHER), "--draw-only"], env=env,
                capture_output=True, text=True, check=True,
            ).stdout.strip()

        with concurrent.futures.ThreadPoolExecutor(8) as pool:
            counts = Counter(pool.map(one, range(10_000)))
        self.assertEqual(set(counts), {"holdout", "graphify", "graphify+scout"})
        for arm, share in (("holdout", 20), ("graphify", 40), ("graphify+scout", 40)):
            # ±2 points is over 4 standard deviations at n=10,000; exact boundaries are in test_arm_boundaries
            self.assertAlmostEqual(counts[arm] / 100, share, delta=2, msg=counts)


class Repos(LauncherCase):
    def assert_session_only(self, argv, arm):
        self.assertEqual(len(argv), 2, argv)
        self.session_id(argv[1])
        self.assertEqual(self.ledger()[-1]["arm"], arm)

    def test_below_fifty_code_files_is_ineligible(self):
        small = self.make_repo("small", files=49)
        self.assert_session_only(self.launch("hi", cwd=small), "ineligible")
        self.assertEqual(self.mise_calls(), [])

    def test_outside_git_is_ineligible(self):
        plain = self.tmp / "plain"
        plain.mkdir()
        self.assert_session_only(self.launch("hi", cwd=plain), "ineligible")
        line = self.ledger()[0]
        self.assertEqual((line["key"], line["head"], line["graph_sha"]), (None, None, None))

    def test_worktree_shares_the_key(self):
        tree = self.tmp / "tree"
        self.git(self.repo, "worktree", "add", "-q", str(tree))
        self.launch(cwd=tree)
        self.assertEqual(self.ledger()[0]["key"], self.key())

    def test_slow_build_is_warming_and_keeps_building(self):
        argv = self.launch("hi", FAKE_SLEEP="3", TRIAL_WAIT_SECONDS="1")
        self.assert_session_only(argv, "warming")
        self.assertFalse((self.graph() / ".ready").exists())
        self.wait_unlocked()
        self.assertTrue((self.graph() / ".ready").exists())

    def test_held_lock_is_warming_without_building(self):
        Path(f"{self.graph()}.lock").mkdir(parents=True)
        self.assert_session_only(self.launch("hi"), "warming")
        self.assertEqual(self.mise_calls(), [])

    def test_lock_older_than_15_minutes_is_cleared(self):
        lock = Path(f"{self.graph()}.lock")
        lock.mkdir(parents=True)
        old = time.time() - 16 * 60
        os.utime(lock, (old, old))
        self.launch("hi")
        self.assertTrue(self.mise_calls())

    def test_failed_build_is_warming_and_releases_lock(self):
        self.assert_session_only(self.launch("hi", FAKE_FAIL="1"), "warming")
        self.wait_unlocked()
        self.assertFalse(self.graph().exists())

    def test_stale_graph_is_updated_in_background(self):
        self.launch()
        self.wait_unlocked()
        built = self.head()
        self.git(self.repo, "commit", "-qm", "more", "--allow-empty")
        self.launch()
        self.assertEqual(self.ledger()[-1]["graph_sha"], built)
        self.wait_unlocked()
        self.assertEqual((self.graph() / ".ready").read_text().strip(), self.head())
        self.assertEqual(
            self.mise_calls()[-1],
            f"exec {GV[0]} {GV[1]} -- graphify update {self.repo} "
            f"GRAPHIFY_OUT={self.graph()}/graphify-out",
        )

    def test_stale_graph_with_held_lock_is_not_updated(self):
        self.launch()
        self.wait_unlocked()
        self.git(self.repo, "commit", "-qm", "more", "--allow-empty")
        Path(f"{self.graph()}.lock").mkdir()
        self.launch()
        self.assertEqual(len(self.mise_calls()), 1)
        self.assertEqual(self.ledger()[-1]["arm"], "graphify")


class PassThrough(LauncherCase):
    def test_arguments_unchanged_and_nothing_logged(self):
        cases = (
            ["-p", "x"], ["--print"], ["-v"], ["--version"], ["-h"], ["--help"],
            ["--session-id", "abc"], ["--session-id=abc"], ["--bg"], ["--background"],
            ["--cloud"], ["--teleport=x"], ["--from-pr", "1"], ["--fork-session"],
            ["mcp", "list"], ["--debug", "update"], ["--", "fix x"],
        )
        for args in cases:
            with self.subTest(args=args):
                self.assertEqual(self.launch(*args), args)
        self.assertEqual(self.ledger(), [])
        self.assertEqual(self.mise_calls(), [])

    def test_env_switch(self):
        self.assertEqual(self.launch("a b", "", GRAPHIFY_TRIAL="off"), ["a b", ""])
        self.assertEqual(self.ledger(), [])

    def test_other_claude_config_dir_skips_graphify(self):
        other = self.tmp / "other-config"
        other.mkdir()
        self.assertEqual(self.launch("fix x", CLAUDE_CONFIG_DIR=str(other)), ["fix x"])
        self.assertEqual(self.ledger(), [])
        self.assertEqual(self.mise_calls(), [])

    def test_default_claude_config_dir_keeps_graphify(self):
        home = self.tmp / "home"
        (home / ".claude").mkdir(parents=True)
        self.launch("hi", HOME=str(home), CLAUDE_CONFIG_DIR=f"{home}/.claude/")
        self.assertEqual(self.ledger()[0]["arm"], "graphify")


class Errors(LauncherCase):
    def test_missing_steering_runs_the_original_command(self):
        (self.kit / "steering.txt").unlink()
        self.assertEqual(self.launch("fix x"), ["fix x"])
        self.assertEqual(self.ledger(), [])

    def test_unwritable_ledger_runs_the_original_command(self):
        (self.kit / "ledger.jsonl").mkdir()
        self.assertEqual(self.launch("fix x", ""), ["fix x", ""])

    def test_unusable_graph_root_runs_the_original_command(self):
        self.graphs.write_text("not a directory")
        self.assertEqual(self.launch("fix x"), ["fix x"])


class Resume(LauncherCase):
    def start(self, number):
        self.draw(number)
        session = self.session_id(self.launch()[0])
        self.draw(HOLDOUT)
        return session

    def assert_resumed(self, args, session, graph=True, scout=False):
        argv = self.launch(*args)
        self.assertEqual(argv[: len(args)], args)
        if graph:
            self.graph_flags(argv[len(args):], scout=scout)
        else:
            self.assertEqual(argv, args)
        line = self.ledger()[-1]
        self.assertEqual((line["arm"], line["session_id"]), ("resume", session))

    def test_resume_by_id_reapplies_the_arm(self):
        session = self.start(SCOUT)
        for args in (["-r", session], ["--resume", session], [f"--resume={session}"]):
            with self.subTest(args=args):
                self.assert_resumed(args, session, scout=True)

    def test_resumed_holdout_gets_nothing(self):
        session = self.start(HOLDOUT)
        self.assert_resumed(["--resume", session], session, graph=False)

    def test_unknown_id_gets_nothing(self):
        session = "00000000-0000-0000-0000-000000000000"
        self.assert_resumed(["--resume", session], session, graph=False)

    def test_picker_gets_graphify(self):
        for args in (["--resume"], ["-r", "--model", "opus"]):
            with self.subTest(args=args):
                self.assert_resumed(args, None)

    def test_continue_uses_the_newest_transcript_of_the_cwd(self):
        older = self.start(HOLDOUT)
        newer = self.start(SCOUT)
        slug = re.sub(r"[^a-zA-Z0-9]", "-", str(self.repo))
        folder = self.projects / slug
        folder.mkdir(parents=True)
        for age, session in ((100, older), (10, newer)):
            file = folder / f"{session}.jsonl"
            file.write_text("{}\n")
            os.utime(file, (time.time() - age,) * 2)
        for flag in ("-c", "--continue"):
            with self.subTest(flag=flag):
                self.assert_resumed([flag], newer, scout=True)

    def test_continue_without_transcript(self):
        self.assert_resumed(["-c"], None, graph=False)


class Probe(LauncherCase):
    def test_probe_takes_the_scout_path(self):
        self.draw(HOLDOUT)
        argv = self.launch("--probe")
        self.assertEqual(argv[0], "-p")
        self.assertIn("graph_stats", argv[1])
        self.assertIn("scout", argv[1])
        session = self.session_id(argv[2])
        self.graph_flags(argv[3:], scout=True)
        [line] = self.ledger()
        self.assertEqual((line["arm"], line["session_id"]), ("probe", session))

    def test_probe_fails_loudly_when_not_eligible(self):
        small = self.make_repo("small", files=1)
        result = self.run_launcher("--probe", cwd=small)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.argv_file.exists())


if __name__ == "__main__":
    unittest.main()
