"""Estimate visibility along a measured, locally parallel span at delivery size."""
import argparse
import json
from surface_rules import scalar


def estimate(detail_mm, span_mm, pixels):
    px = scalar(detail_mm, 1e-9) * scalar(pixels, 1e-9) / scalar(span_mm, 1e-9)
    return {'pixels': px, 'test_filtered_variant': px < 2}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('detail_mm', type=float)
    p.add_argument('span_mm', type=float)
    p.add_argument('pixels', type=float, nargs='+', help='Span in each delivered view')
    a = p.parse_args()
    print(json.dumps([estimate(a.detail_mm, a.span_mm, x) for x in a.pixels], indent=2))
