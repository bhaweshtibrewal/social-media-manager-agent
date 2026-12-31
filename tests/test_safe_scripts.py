"""The mistakes a tester found: a post lost without a word, a folder deleted, an empty file called clean."""
import contextlib
import importlib.util
import io
import pathlib
import tempfile

S = pathlib.Path(__file__).resolve().parent.parent / "skills/social-media-manager-agent/scripts"


def load(name):
    spec = importlib.util.spec_from_file_location(name + "_safe", S / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def call(mod, *args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            code = mod.main(list(args))
        except SystemExit as e:
            code = e.code
    return code, buf.getvalue()


HEAD = "slot_id,date,time,poster,status,text_x\n"


def test_two_rows_for_one_slot_stop_the_kit():
    with tempfile.TemporaryDirectory() as t:
        p = pathlib.Path(t, "w.csv")
        p.write_text(HEAD + "1,2027-01-04,09:00,Ana,approved,first\n1,2027-01-04,09:00,ana,Approved,second\n")
        code, out = call(load("post_kit"), str(p), "--out", t + "/kit")
        assert code == 1 and "2 approved rows with the same slot_id" in out and not pathlib.Path(t, "kit").exists()


def test_an_earlier_kit_is_moved_not_deleted():
    with tempfile.TemporaryDirectory() as t:
        p = pathlib.Path(t, "w.csv")
        p.write_text(HEAD + "1,2027-01-04,09:00,Ana,approved,first\n", encoding="utf-8-sig")
        kit = load("post_kit")
        assert call(kit, str(p), "--out", t + "/kit")[0] == 0
        note = next(pathlib.Path(t, "kit").rglob("post.txt")).with_name("my-note.txt")
        note.write_text("mine")
        assert call(kit, str(p), "--out", t + "/kit")[0] == 0
        kept = list(pathlib.Path(t, "kit").rglob("my-note.txt"))
        assert len(kept) == 1 and "replaced-" in str(kept[0])


def test_no_rows_is_not_clean():
    with tempfile.TemporaryDirectory() as t:
        p = pathlib.Path(t, "r.csv")
        p.write_text("slot_id,link\n")
        code, out = call(load("utm_check"), str(p))
        assert code == 2 and "nothing checked" in out
