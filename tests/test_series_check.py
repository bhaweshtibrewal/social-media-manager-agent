import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "social-media-manager-agent"
SCRIPT = SKILL / "scripts" / "series_check.py"
sys.path.insert(0, str(SCRIPT.parent))
import series_check as C  # noqa: E402

HEAD = "date,platform,series,result\n"


def run(text, *args, raw=None):
    with tempfile.TemporaryDirectory() as tmp:
        p = pathlib.Path(tmp, "log.csv")
        p.write_bytes(raw if raw is not None else text.encode("utf-8"))
        r = subprocess.run([sys.executable, "-I", str(SCRIPT), str(p), *args], capture_output=True, text=True, timeout=60)
    assert "Traceback" not in r.stderr, r.stderr
    return r


def test_bad_logs_stop_with_a_message():
    for text, word in (("", "missing column"), (HEAD, "no post"), ("date,series,result\n2027-01-04,a,1\n", "platform"),
                       (HEAD + "4 Jan,x,a,1\n", "line 2"), (HEAD + "2027-01-04,x,a,many\n", "line 2"),
                       (HEAD + "2027-01-04,x,a,-1\n", "line 2"), (HEAD + '2027-01-04,x,a,"1,2"\n', "line 2"),
                       (HEAD + "2027-01-04,x,a,nan\n", "line 2"), (HEAD + "2027-01-04,,a,1\n", "line 2")):
        r = run(text)
        assert r.returncode == 2 and word in r.stderr, (text, r.stderr)
    assert run("", raw=b"\xff\xfe\x00").returncode == 2


def test_one_row_is_not_judged():
    r = run(HEAD + "2027-01-04,X,Fixes,3\n")
    assert r.returncode == 0 and "TOO FEW" in r.stdout


def test_amounts_and_quoted_names():
    assert C.number("1,234.50") == 1234.5 and C.number("1 234") == 1234
    r = run(HEAD + '2027-01-04,x,"Fixes, ""small"" ones","1,234.50"\n')
    assert 'Fixes, "small" ones' in r.stdout and "1234.5" in r.stdout


def _log(own, others, months=("01", "02")):
    rows = [HEAD]
    for m in months:
        rows += [f"2027-{m}-{d:02d},x,own,{v}\n" for d, v in enumerate(own, 1)]
        rows += [f"2027-{m}-{d:02d},x,other,{v}\n" for d, v in enumerate(others, 1)]
    return "".join(rows)


def test_drop_needs_two_months_running():
    assert run(_log([1, 1], [4, 4])).returncode == 1
    assert run(_log([1, 1, 1, 1], [4, 4], months=("01",))).returncode == 0
    assert run(_log([2, 2], [4, 4])).returncode == 0        # exactly half is not under half
    assert run(_log([1, 1], [4, 4], months=("01", "03"))).returncode == 0


def test_lucky_post_is_named():
    r = run(_log([3, 3, 3, 60], [5, 5, 5, 5], months=("01",)))
    assert "LUCKY" in r.stdout and "one post of 60" in r.stdout


def test_series_are_compared_inside_a_platform_only():
    rows = HEAD + "".join(f"2027-0{m}-0{d},linkedin,a,1\n2027-0{m}-0{d},x,b,50\n" for m in (1, 2) for d in range(1, 5))
    r = run(rows)
    assert r.returncode == 0 and r.stdout.count("nothing to compare it with") == 2


def test_shown_run_is_real():
    out = run((ROOT / "examples" / "results.csv").read_text(encoding="utf-8")).stdout.strip()
    assert out in (ROOT / "README.md").read_text(encoding="utf-8")
    assert out in (SKILL / "references" / "worked-example.md").read_text(encoding="utf-8")
