import math

from .bots import DEFAULT_SLIDER, SLIDER_KEYS

SIZE = 360
CENTER = SIZE / 2
RADIUS = 110
RINGS = (0.25, 0.5, 0.75, 1.0)
LABEL_GAP = 1.2


def angle(index, count):
    return -math.pi / 2 + 2 * math.pi * index / count


def point(index, value, count=len(SLIDER_KEYS)):
    theta = angle(index, count)
    x = round(CENTER + RADIUS * value * math.cos(theta), 1)
    y = round(CENTER + RADIUS * value * math.sin(theta), 1)
    return x, y


def points_attr(values):
    pairs = (point(index, value, len(values)) for index, value in enumerate(values))
    return " ".join(f"{x},{y}" for x, y in pairs)


def axis(index, key):
    return {"key": key, "end": point(index, 1), "label": point(index, LABEL_GAP)}


def radar(sliders):
    values = [sliders.get(key, DEFAULT_SLIDER) for key in SLIDER_KEYS]
    return {
        "size": SIZE,
        "center": CENTER,
        "radius": RADIUS,
        "shape": points_attr(values),
        "rings": [points_attr([ring] * len(values)) for ring in RINGS],
        "axes": [axis(index, key) for index, key in enumerate(SLIDER_KEYS)],
    }
