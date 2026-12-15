import json
import shutil

from PIL import Image

from _helpers import run_script


def test_direct_delivery_without_sheets(tmp_path):
    gifs = tmp_path / "gifs"
    gifs.mkdir()
    frames = []
    for color in (1, 2):
        frame = Image.new("P", (32, 32), 0)
        frame.putpalette([0, 0, 0, 255, 0, 0, 0, 255, 0] + [0] * 759)
        frame.paste(color, (8, 8, 24, 24))
        frames.append(frame)
    frames[0].save(gifs / "01.gif", save_all=True, append_images=frames[1:],
                   duration=100, loop=0, transparency=0, disposal=2)
    for index in range(2, 10):
        shutil.copy2(gifs / "01.gif", gifs / ("%02d.gif" % index))
    output = tmp_path / "delivery"
    run_script("package_delivery.py", ["--route", "C", "--gif-dir", gifs, "--output-dir", output])
    manifest = json.loads((output / "manifest.json").read_text())
    assert manifest["route"] == "C" and manifest["gif_count"] == 9
    assert not (output / "sheet-screen.png").exists()
    assert manifest["warnings"] == []
    assert (output / "da-motion-sticker-pack.zip").exists()
    frames[0].save(gifs / "01.gif", transparency=0)
    result = run_script("package_delivery.py", ["--route", "C", "--gif-dir", gifs,
                        "--output-dir", tmp_path / "invalid"], check=False)
    assert result.returncode != 0
    assert not (tmp_path / "invalid").exists()
