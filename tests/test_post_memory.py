import contextlib
import importlib.util
import io
import pathlib
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("post_memory", ROOT / "skills/social-media-manager-agent/scripts/post_memory.py")
pm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pm)
P, O = "date,platform,series,subject,first_line,result\n", "date,kind,subject,text,asked\n"


def run(posts, open_=None, drafts=None, today="2027-03-01"):
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t)
        (d / "p.csv").write_bytes(posts if isinstance(posts, bytes) else posts.encode())
        args = [str(d / "p.csv"), "--today", today]
        for flag, text in (("--open", open_), ("--drafts", drafts)):
            if text is not None:
                (d / flag[2:]).write_text(text)
                args += [flag, str(d / flag[2:])]
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = pm.main(args)
        return code, out.getvalue() + err.getvalue()


def test_recent_subject_waits_and_a_strong_one_returns_after_two_weeks():
    posts = P + '2027-02-10,x,a,Deposits,"Pay, first","1,234.50"\n2027-02-11,x,a,prices,Two,10\n2027-02-12,x,a,Hours,Three,10\n'
    code, out = run(posts, O + "2027-02-20,question,deposits,D?,1\n2027-02-20,question,prices,P?,9\n")
    assert code == 0 and "1. question: deposits" in out and "WAIT  prices" in out
    out = run(posts, O + "2027-02-20,question,deposits,D?,1\n", today="2027-02-18")[1]
    assert "WAIT  deposits" in out


def test_one_of_each_kind_first_and_more_people_win():
    posts = P + "2026-01-01,x,a,old,Old,3\n"
    out = run(posts, O + "2027-02-27,fix,a,A,5\n2027-02-27,Fix,b,B,4\n2027-02-27,question,c,C,2\n2027-02-27,decision,d,D,\n")[1]
    assert out.index("fix: a") < out.index("question: c") < out.index("decision: d") and "fix: b" not in out


def test_result_is_judged_against_its_own_platform():
    posts = P + "".join(f"2026-0{m}-01,big,s,s{m},f,1000\n2026-0{m}-01,small,s,t{m},f,2\n" for m in range(1, 6)) + "2026-08-01,small,s,win,f,8\n"
    f = pm.strength([dict(p) for p in _posts(posts)])
    assert f["win"][0] == 4 and f["s1"][0] == 1


def _posts(text):
    with tempfile.TemporaryDirectory() as t:
        p = pathlib.Path(t, "p.csv")
        p.write_text(text)
        return pm.load_posts(str(p))[0]


def test_a_repeat_is_found_in_any_script_and_an_opening_used_too_often():
    posts = P + "2027-01-01,x,a,s,昨天早上六点客户收到了提醒,3\n2027-01-02,x,a,s,We just shipped a map,3\n2027-01-03,x,a,s,We just fixed tax,3\n"
    code, out = run(posts, drafts="昨天早上六点客户收到了一个提醒\n---\nWe just added cats\n---\nNobody told me about Sundays\n")
    assert code == 1 and "REPEATS 2027-01-01" in out and "SAME OPENING: 2" in out and out.count("no earlier first line") == 1


def test_waiting_questions_and_old_fixes():
    out = run(P + "2026-01-01,x,a,s,f,3\n", O + "2027-01-05,fix,map,M,\n2027-02-25,question,new,N,5\n2027-01-10,question,old,Old one?,1\n2027-01-10,question,older,Older?,1\n2027-02-25,decision,z,Z,\n")[1]
    assert "this fix is 55 days old" in out and "waits since 50 days" in out


def test_bad_input_is_named_and_nothing_read_is_never_ok():
    code, out = run(P + "2027-01-01,x,a,s,f,3\n1/2/27,x,a,s,f,3\n2027-01-01,x,a,s,f,many\n", O + "2027-02-25,idea,z,Z,\n2027-02-25,fix,y,Y,\n")
    assert code == 1 and out.count("NOT READ") == 3 and 'kind "idea"' in out
    for posts, open_ in (("", O), (P, O + "2027-02-25,fix,y,Y,\n"), ("date,platform\n2027-01-01,x\n", O), (P + "2027-01-01,x,a,s,f,3\n", ""), (P + "2027-01-01,x,a,s,f,3\n", O)):
        assert run(posts, open_)[0] == 2
    assert run(P + "2027-01-01,x,a,s,f,3\n")[0] == 2


def test_utf16_from_excel_and_one_row():
    assert run((P + "2027-01-01,x,a,s,f,3\n").replace(",", "\t").encode("utf-16"), O + "2027-02-25,fix,y,Y,\n")[0] == 0


def test_worked_example_and_readme_show_what_the_script_prints():
    ex = ROOT / "examples"
    for more in (["--open", str(ex / "open.csv")], ["--drafts", str(ex / "drafts.txt")]):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            pm.main([str(ex / "posts.csv"), "--today", "2027-03-01", *more])
        assert buf.getvalue().rstrip() in (ROOT / "skills/social-media-manager-agent/references/worked-example.md").read_text()
