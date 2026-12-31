import importlib.util
import pathlib

P = pathlib.Path(__file__).resolve().parents[1] / "skills/social-media-manager-agent/scripts/utm_check.py"
spec = importlib.util.spec_from_file_location("utm_check", P)
uc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(uc)
REQ = ("utm_source", "utm_medium", "utm_campaign")
GOOD = "https://www.example.com/guide?utm_source=linkedin&utm_medium=social&utm_campaign=weekly-tips"


def test_good_link_passes():
    assert uc.check_link(GOOD, REQ, {"linkedin", "x"}, "social") == []


def test_raw_space_cuts_a_tag_in_a_link_cell():
    link = GOOD.replace("weekly-tips", "new year")
    problems, count = uc.check_rows([{"id": "A", "Link": "  " + link + "  "}])
    assert count == 1 and len(problems) == 1
    assert problems[0].startswith("A: ") and "space" in problems[0] and "utm_campaign" in problems[0]


def test_encoded_spaces_prose_and_multiple_links_stay_quiet():
    rows = [{"link": "  " + GOOD + "  "},
            {"link": GOOD.replace("weekly-tips", "new%20year")},
            {"link": GOOD.replace("weekly-tips", "new+year")},
            {"link": f"See {GOOD} for details."},
            {"link": f"{GOOD}. Read more here."},
            {"link": f"{GOOD} and {GOOD}"}]
    assert uc.check_rows(rows) == ([], 7)


def test_missing_and_case_and_allowlist():
    p = uc.check_link("https://www.example.com/?utm_source=LinkedIn&utm_medium=social", REQ, {"linkedin"}, "social")
    joined = " ".join(p)
    assert "missing utm_campaign" in joined and "not lower case" in joined
    p = uc.check_link(GOOD.replace("linkedin", "facebook"), REQ, {"linkedin", "x"})
    assert any("not on the allowlist" in x for x in p)


def test_rows_with_no_link_and_two_links():
    rows = [{"post_id": "P1", "link": ""},
            {"post_id": "P2", "Link": GOOD + " and https://www.example.com/pricing"}]
    probs, n = uc.check_rows(rows, sources={"linkedin"}, medium="social")
    assert n == 2
    assert probs[0] == "P1: no link in column 'link'"
    assert any(p.startswith("P2: missing utm_source") for p in probs)


# Found by an independent review on 2026-12-31.
def test_a_broken_address_does_not_stop_the_check():
    import contextlib
    import io
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d, "r.csv")
        f.write_text(f"id,link\nA,https://[x?utm_source=a\nB,https://a.b/\x1b[2J‮x\nC,{GOOD}\n", encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = uc.main([str(f)])
    said = out.getvalue()
    assert code == 1 and "A: not a valid address" in said and "B: missing utm_source" in said and "3 rows, 3 links, 4 problems" in said, said
    assert "\x1b" not in said and "‮" not in said, repr(said)
