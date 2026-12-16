import pytest

from builder.bots import SLIDER_KEYS
from builder.radar import CENTER, point, points_attr, radar


@pytest.mark.parametrize(
    "index, expected",
    [
        (0, (180.0, 70.0)),
        (2, (290.0, 180.0)),
        (4, (180.0, 290.0)),
        (6, (70.0, 180.0)),
    ],
)
def test_full_value_reaches_the_outer_ring(index, expected):
    assert point(index, 1) == expected


def test_zero_value_sits_at_the_center():
    assert point(3, 0) == (CENTER, CENTER)


def test_half_value_is_halfway_out():
    assert point(2, 0.5) == (235.0, 180.0)


def test_points_attr_formats_pairs():
    assert points_attr([1, 1, 1, 1]) == "180.0,70.0 290.0,180.0 180.0,290.0 70.0,180.0"


def test_radar_has_one_axis_and_point_per_slider():
    chart = radar(dict.fromkeys(SLIDER_KEYS, 1.0))
    assert [axis["key"] for axis in chart["axes"]] == SLIDER_KEYS
    assert len(chart["shape"].split()) == 8
    assert chart["shape"] == chart["rings"][-1]


def test_radar_defaults_missing_sliders_to_half():
    chart = radar({})
    assert chart == radar(dict.fromkeys(SLIDER_KEYS, 0.5))
    assert chart["shape"] == chart["rings"][1]
