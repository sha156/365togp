"""Exercise the width check with an unscaled crop from Guitar Pro 8 at 115%."""

from pathlib import Path
from runpy import run_path

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
check_width = run_path(str(ROOT / "skills/guitar-tab-to-gp/scripts/check_system_width.py"))["check_width"]
BANDS = [(230, 285), (370, 453), (798, 851), (918, 1004)]


def test_friday_and_saturday_edges():
    with Image.open(ROOT / "docs/images/week09-gp8.png") as image:
        assert check_width(image, (18, 1803), BANDS) == [(72, 1737)] * 4


def test_truncated_page_cannot_pass_as_matching_edges():
    with Image.open(ROOT / "docs/images/week09-gp8.png") as image:
        with pytest.raises(ValueError, match="crop boundary"):
            check_width(image, (18, 1500), BANDS)


def test_incomplete_tab_staff():
    with Image.open(ROOT / "docs/images/week09-gp8.png") as image:
        with pytest.raises(ValueError, match="Expected 6 lines"):
            check_width(image, (18, 1803), BANDS[:-1] + [(918, 980)])
