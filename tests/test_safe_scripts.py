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


TAGS = "https://a.example/?utm_source=x&utm_medium=social&utm_campaign=c"


def test_two_links_with_only_a_sign_between_them_are_two_links():
    uc = load("utm_check")
    for sign in (";", ",", "|"):
        problems, n = uc.check_rows([{"id": "A", "link": TAGS + sign + "https://a.example/pricing"}])
        assert n == 2 and len(problems) == 3, (sign, problems)
    assert uc.check_rows([{"link": TAGS + "&next=https://a.example/b"}]) == ([], 1)


def test_a_text_cut_at_a_comma_stops_the_kit():
    with tempfile.TemporaryDirectory() as t:
        p = pathlib.Path(t, "w.csv")
        p.write_text(HEAD + "1,2027-01-04,09:00,Ana,approved,We fixed it, finally\n")
        code, out = call(load("post_kit"), str(p), "--out", t + "/kit")
        assert code == 1 and "1: more cells than columns" in out and not pathlib.Path(t, "kit").exists(), out
        p.write_text(HEAD + '1,2027-01-04,09:00,Ana,approved,"We fixed it, finally",,\n')
        assert call(load("post_kit"), str(p), "--out", t + "/kit")[0] == 0


def test_alt_text_without_its_picture_stops_the_kit():
    with tempfile.TemporaryDirectory() as t:
        p = pathlib.Path(t, "w.csv")
        p.write_text(HEAD.strip() + ",images,alt\n1,2027-01-04,09:00,Ana,approved,Hi,,A chart\n")
        code, out = call(load("post_kit"), str(p), "--plan")
        assert code == 1 and "0 images but 1 alt lines" in out, out


POSTS = "date,platform,series,subject,first_line,result\n"


def test_a_result_cut_at_its_comma_is_not_read_as_one():
    with tempfile.TemporaryDirectory() as t:
        p, o = pathlib.Path(t, "p.csv"), pathlib.Path(t, "o.csv")
        p.write_text(POSTS + "2027-01-04,x,a,s,f,1,234\n2027-01-05,x,a,s,g,900\n")
        o.write_text("date,kind,subject,text\n2027-02-25,fix,y,Y\n2027-02-25,fix,z,Faster, at last\n")
        code, out = call(load("series_check"), str(p))
        assert code == 2 and "line 2" in out and "more cells" in out, out
        code, out = call(load("post_memory"), str(p), "--open", str(o), "--today", "2027-03-01")
        assert code == 1 and "posts row 2: more cells" in out and "open row 3: more cells" in out and "Read: 1 posts" in out, out


def test_both_scripts_read_the_same_posts_file():
    with tempfile.TemporaryDirectory() as t:
        p = pathlib.Path(t, "p.csv")
        text = POSTS + "2027-01-04,x,a,s,f,12\n"
        for raw in (text.replace(",", ";").encode(), text.replace(",", "\t").encode("utf-16")):
            p.write_bytes(raw)
            assert len(load("post_memory").load_posts(str(p))[0]) == 1
            code, out = call(load("series_check"), str(p))
            assert code == 0 and "TOO FEW" in out, out
