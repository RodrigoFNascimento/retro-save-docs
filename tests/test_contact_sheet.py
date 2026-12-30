from retrosave.contact_sheet import MISSING, main
from retrosave.screen import Image, decode_png, encode_png


def shot(colour: bytes, width: int = 2, height: int = 2) -> bytes:
    return encode_png(Image(width, height, 3, colour * (width * height)))


def test_joins_shots_by_name_and_marks_the_missing_one(tmp_path, capsys):
    (tmp_path / "a.png").write_bytes(shot(b"\1\2\3"))
    (tmp_path / "c.png").write_bytes(shot(b"\4\5\6"))
    assert main(["sheet", "a", "b", "c.png", "--folder", str(tmp_path), "--columns", "2"]) == 0
    sheet = decode_png((tmp_path / "sheet.png").read_bytes())
    assert (sheet.width, sheet.height) == (4, 4)
    assert sheet.pixels[:12] == b"\1\2\3" * 2 + MISSING * 2
    assert sheet.pixels[24:30] == b"\4\5\6" * 2
    assert "missing: " in capsys.readouterr().out


def test_a_name_with_a_dot_keeps_it(tmp_path):
    (tmp_path / "run.1.png").write_bytes(shot(b"\1\2\3"))
    assert main(["sheet", "run.1", "--folder", str(tmp_path)]) == 0


def test_no_shot_at_all_is_an_error(tmp_path):
    assert main(["sheet", "a", "--folder", str(tmp_path)]) == 1
    assert not (tmp_path / "sheet.png").exists()
