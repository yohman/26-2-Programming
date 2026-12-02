"""ASCII Studio: run with python3 camera.py. Press Q or Esc to quit."""

from argparse import ArgumentParser
from math import hypot, sin, tau
from time import monotonic


RAMP = " .:-=+*#%@"
COLS = 96
CELL_W, CELL_H = 10, 18


def level_index(value):
    """Translate brightness from 0 to 255 into an index into RAMP."""
    return value * (len(RAMP) - 1) // 255


def sample_grid(cols, rows, phase):
    """A moving test face made from synthetic brightness values, with no camera."""
    def brightness(x, y):
        radius = hypot(x, y)
        if radius > 1:
            return 0
        if abs(abs(x) - 0.35) < 0.12 and abs(y + 0.22) < 0.13:
            return 0
        if y > 0.12 and abs(hypot(x, y - 0.02) - 0.5) < 0.09:
            return 0
        return min(255, int(110 + 110 * (1 - radius) + 40 * (1 - y) / 2))

    shift = 0.17 * cols * sin(tau * phase / 4)
    return [[level_index(brightness(
                (col + 0.5 - cols / 2 - shift) / (rows * 0.82),
                (row + 0.5 - rows / 2) / (rows * 0.46),
            )) for col in range(cols)] for row in range(rows)]


def preview():
    return "\n".join("".join(RAMP[index] for index in row).rstrip()
                     for row in sample_grid(48, 19, 0))


def camera_grid(frame, cv, np):
    gray = cv.cvtColor(cv.flip(frame, 1), cv.COLOR_BGR2GRAY)
    height, width = gray.shape
    rows = max(1, round(COLS * height / width * CELL_W / CELL_H))
    reduced = cv.resize(gray, (COLS, rows), interpolation=cv.INTER_AREA)
    return level_index(reduced.astype(np.uint16))


def glyph_bank(cv, np):
    """Rasterize each ASCII glyph once, in a fixed-size cell."""
    bank = np.zeros((len(RAMP), CELL_H, CELL_W, 3), dtype=np.uint8)
    bank[:] = (24, 19, 12)  # dark blue, stored in BGR order
    font = cv.FONT_HERSHEY_PLAIN
    for tile, letter in zip(bank, RAMP):
        (width, _), _ = cv.getTextSize(letter, font, 0.9, 1)
        cv.putText(tile, letter, ((CELL_W - width) // 2, 13),
                   font, 0.9, (178, 255, 160), 1, cv.LINE_AA)
    return bank


def show(args, cv, np):
    title = "ASCII CAM  /  " + ("DEMO (no camera)" if args.demo else "LIVE")
    capture = None if args.demo else cv.VideoCapture(args.device)
    started = monotonic()
    try:
        if capture is not None and not capture.isOpened():
            raise SystemExit("Could not open the camera. Check permissions or try: python3 camera.py --demo")
        bank = glyph_bank(cv, np)
        cv.namedWindow(title, cv.WINDOW_AUTOSIZE)
        while True:
            elapsed = monotonic() - started
            if args.demo:
                grid = np.asarray(sample_grid(COLS, 40, elapsed))
            else:
                ok, frame = capture.read()
                if not ok or frame is None:
                    raise SystemExit("No camera frame. Close other camera apps or try --demo.")
                grid = camera_grid(frame, cv, np)
            rows, cols = grid.shape
            canvas = bank[grid].transpose(0, 2, 1, 3, 4).reshape(rows * CELL_H, cols * CELL_W, 3)
            cv.imshow(title, canvas)
            if (cv.waitKey(33) & 255) in (27, ord("q"), ord("Q")):
                break
            if args.seconds is not None and elapsed >= args.seconds:
                break
            try:
                if cv.getWindowProperty(title, cv.WND_PROP_VISIBLE) == 0:
                    break
            except cv.error:
                break  # The window was closed.
    except KeyboardInterrupt:
        pass
    finally:
        if capture is not None:
            capture.release()
        cv.destroyAllWindows()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="animate a test face without using the camera")
    parser.add_argument("--preview", action="store_true", help="print one sample frame without OpenCV")
    parser.add_argument("--device", type=int, default=0, help="camera index (default: 0)")
    parser.add_argument("--seconds", type=float, help="close automatically after this many seconds")
    args = parser.parse_args()
    if args.preview:
        print(preview())
        return
    try:
        import cv2 as cv
        import numpy as np
    except ImportError as exc:
        raise SystemExit('Install the GUI version of OpenCV: python3 -m pip install "opencv-python<5"') from exc
    if hasattr(cv, "currentUIFramework") and not cv.currentUIFramework():
        raise SystemExit("This Python has a headless OpenCV build. Use opencv-python, not opencv-python-headless.")
    show(args, cv, np)


if __name__ == "__main__":
    main()
