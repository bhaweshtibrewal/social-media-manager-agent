import importlib.util
import pathlib
import tempfile

P = pathlib.Path(__file__).resolve().parents[1] / "skills/social-media-manager-agent/scripts/post_kit.py"
spec = importlib.util.spec_from_file_location("post_kit", P)
pk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pk)

HEAD = "slot_id,date,time,poster,status,text_linkedin,text_x,images,alt,link\n"


def _setup(rows):
    d = pathlib.Path(tempfile.mkdtemp())
    (d / "a.png").write_bytes(b"x")
    (d / "week.csv").write_text(HEAD + rows, encoding="utf-8")
    return d


def test_order_and_skip():
    d = _setup("B2,2027-01-05,09:30,company,approved,Second post,Short,,,\n"
               "A1,2027-01-04,18:00,founder,approved,First post,,a.png,A chart of weekly sign-ups,https://example.com\n"
               "C3,2027-01-04,08:00,company,draft,Not ready,,,,\n")
    ready, skipped, problems = pk.plan(pk.load(d / "week.csv"), d)
    assert problems == []
    assert [r["sid"] for r in ready] == ["A1", "B2"]
    assert skipped == ["C3: status 'draft'"]


def test_build_writes_folders():
    d = _setup("A1,2027-01-04,18:00,founder,approved,First post,X copy,a.png,A chart,https://example.com\n")
    ready, _, _ = pk.plan(pk.load(d / "week.csv"), d)
    made = pk.build(ready, d / "kit")
    slot = made[0]
    assert slot.relative_to(d / "kit").as_posix() == "2027-01-04-Mon/1800-founder-A1"
    assert (slot / "linkedin.txt").read_text().strip() == "First post"
    assert (slot / "x.txt").exists()
    assert (slot / "A1 1 of 1.png").exists()
    post = (slot / "post.txt").read_text()
    assert "Link: https://example.com" in post and "Alt text 1 of 1: A chart" in post


def test_problems_block_the_kit():
    d = _setup("A1,2027-01-04,18:00,founder,approved,,,missing.png,,\n")
    _, _, problems = pk.plan(pk.load(d / "week.csv"), d)
    joined = " | ".join(problems)
    assert "no platform text" in joined and "image not found" in joined and "1 images but 0 alt lines" in joined
    assert pk.main([str(d / "week.csv"), "--plan"]) == 1


# Found by an independent review on 2026-12-31.
def _problems(row, head=HEAD):
    d = _setup("")
    (d / "week").mkdir()
    (d / "id_secret").write_text("PRIVATE KEY abc")
    (d / "week" / "key.txt").write_text("PRIVATE KEY abc")
    (d / "week" / "ok.PNG").write_bytes(b"x")
    (d / "week" / "link.png").symlink_to(d / "id_secret")
    (d / "week" / "week.csv").write_text(head + row, encoding="utf-8")
    code = pk.main([str(d / "week" / "week.csv"), "--out", str(d / "kit")])
    assert (code == 0) == (d / "kit").exists()
    return pk.plan(pk.load(d / "week" / "week.csv"), d / "week")[2]


def test_only_pictures_from_the_folder_of_the_week_go_into_the_kit():
    for image in ("../id_secret", "../a.png", "/etc/passwd", "link.png"):
        assert "outside the folder" in " ".join(_problems(f"s1,2027-01-04,18:00,founder,approved,Text,,{image},A,\n")), image
    assert "not a picture, video or PDF" in " ".join(_problems("s1,2027-01-04,18:00,founder,approved,Text,,key.txt,A,\n"))
    assert _problems("s1,2027-01-04,18:00,founder,approved,Text,,ok.PNG,A,\n") == []


def test_no_text_is_written_over_by_another():
    head = "slot_id,date,time,poster,status,text_x,text_{},images,alt,link\n"
    row = "s1,2027-01-04,18:00,founder,approved,Text,lost text,,,\n"
    assert "post.txt is the kit's own file" in " ".join(_problems(row, head.format("post")))
    assert "two columns would write the same file" in " ".join(_problems(row, head.format("X")))
    assert _problems(row, head.format("post2")) == []
