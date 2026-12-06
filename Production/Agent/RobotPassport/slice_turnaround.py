"""Detect the 4 robot views (0°/45°/90°/180°) in a studio turnaround sheet and output
safe `crop` boxes and exact `span_px: [crown_y, floor_y]` coordinates for book.json."""
import argparse
import json
from pathlib import Path
from PIL import Image
import numpy as np


def analyze(image_path: Path, margin: int = 12):
    im = Image.open(image_path).convert('RGB')
    arr = np.array(im).astype(float)
    h, w, _ = arr.shape
    edge = np.concatenate([arr[:, :min(30, w // 20)], arr[:, -min(30, w // 20):]], axis=1)
    row_bg = np.median(edge, axis=1, keepdims=True)
    diff = np.linalg.norm(arr - row_bg, axis=2)

    y0, y1 = int(h * 0.08), int(h * 0.82)
    col_score = (diff[y0:y1, :] > 22).sum(axis=0)
    segs = []
    in_seg = False
    start = 0
    for x in range(w):
        if col_score[x] > 25 and not in_seg:
            start, in_seg = x, True
        elif col_score[x] <= 25 and in_seg:
            if x - start > w * 0.05:
                segs.append((start, x))
            in_seg = False
    if in_seg and w - start > w * 0.05:
        segs.append((start, w))

    labels = ['Front (0°)', 'Three-quarter (45°)', 'Profile (90°)', 'Back (180°)']
    results = []
    for idx, (x0, x1) in enumerate(segs):
        left_gap = x0 if idx == 0 else (x0 - segs[idx - 1][1]) // 2
        right_gap = (w - x1) if idx == len(segs) - 1 else (segs[idx + 1][0] - x1) // 2
        cl = max(0, x0 - min(margin, max(2, left_gap - 2)))
        cr = min(w, x1 + min(margin, max(2, right_gap - 2)))

        sub_diff = diff[:, x0:x1]
        active_y = np.where((sub_diff > 28).any(axis=1))[0]
        crown_y = int(active_y[0]) if len(active_y) else 0
        # Floor contact: bottommost dark wheel/foot pixel in bottom 25%
        foot_band = row_bg[int(h * 0.72):int(h * 0.98), :, 0] - arr[int(h * 0.72):int(h * 0.98), x0:x1].mean(axis=2)
        dark_y = np.where((foot_band > 55).any(axis=1))[0]
        floor_y = int(dark_y[-1] + int(h * 0.72)) if len(dark_y) else (int(active_y[-1]) if len(active_y) else h - 1)
        results.append({
            'view': labels[idx] if idx < len(labels) else f'View {idx + 1}',
            'crop': [int(cl), 0, int(cr), int(h)],
            'span_px': [crown_y, floor_y],
            'clear_gap_left_px': int(x0 - cl),
            'clear_gap_right_px': int(cr - x1),
        })
    return {'image': str(image_path), 'size': [w, h], 'views': results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image', type=Path, help='Path to 4-view turnaround image')
    parser.add_argument('--margin', type=int, default=14, help='Max horizontal padding around each view')
    args = parser.parse_args()
    print(json.dumps(analyze(args.image, args.margin), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
