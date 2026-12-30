"""First run: each script runs from a folder with no .crew/ setup files and returns a normal exit code (0 clean, 1 findings)."""
import contextlib
import importlib.util
import io
import os
import pathlib
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "social-media-manager-agent" / "scripts"
CASES = {
    "series_check.py": lambda tmp: [_write(tmp, "log.csv", "date,platform,series,result\n2027-01-04,x,a,3\n")],
    "post_kit.py": lambda tmp: [_write(tmp, 'week.csv', 'slot_id,date,time,poster,status\n'), '--plan'],
}


def _write(tmp, name, text):
    p = pathlib.Path(tmp, name)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return str(p)


def test_first_run_with_no_crew_folder():
    for name, setup in CASES.items():
        spec = importlib.util.spec_from_file_location("first_run_" + name[:-3], SCRIPTS / name)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        with tempfile.TemporaryDirectory() as tmp:
            assert not pathlib.Path(tmp, ".crew").exists()
            old = os.getcwd()
            os.chdir(tmp)
            try:
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    try:
                        rc = mod.main(setup(tmp))
                    except SystemExit as e:
                        rc = e.code
            finally:
                os.chdir(old)
            assert (0 if rc is None else rc) in (0, 1), (name, rc)
