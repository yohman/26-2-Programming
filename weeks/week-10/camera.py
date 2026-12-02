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
    height, width = frame.shape[:2]
    rows = max(1, round(COLS * height / width * CELL_W / CELL_H))
    pixels = cv.resize(cv.flip(frame, 1), (COLS, rows), interpolation=cv.INTER_AREA)
    gray = cv.cvtColor(pixels, cv.COLOR_BGR2GRAY)
    return level_index(gray.astype(np.uint16)), pixels


def glyph_bank(cv, np):
    """Rasterize each ASCII glyph once as an opacity mask."""
    bank = np.zeros((len(RAMP), CELL_H, CELL_W), dtype=np.uint8)
    font = cv.FONT_HERSHEY_PLAIN
    for tile, letter in zip(bank, RAMP):
        (width, _), _ = cv.getTextSize(letter, font, 0.9, 1)
        cv.putText(tile, letter, ((CELL_W - width) // 2, 13),
                   font, 0.9, 255, 1, cv.LINE_AA)
    return bank.astype(np.float32) / 255


def demo_colors(rows, cols, np):
    """A synthetic blue-to-orange color ramp for no-camera mode."""
    x = np.linspace(0, 1, cols, dtype=np.float32)
    palette = np.stack((255 * (1 - x), 95 + 100 * np.sin(np.pi * x), 255 * x), axis=-1)
    return np.broadcast_to(palette, (rows, cols, 3))


def render_grid(grid, bank, np, colors=None):
    """Render a fixed grid of glyphs, optionally tinted by the sampled pixels."""
    background = np.array([24, 19, 12], dtype=np.float32)
    if colors is None:
        ink = np.array([178, 255, 160], dtype=np.float32)
    else:
        # Lift dark channels slightly so the colors read on a projector.
        ink = 50 + colors.astype(np.float32)[:, :, None, None, :] * (205 / 255)
    coverage = bank[grid][..., None]
    cells = (background + coverage * (ink - background)).astype(np.uint8)
    rows, cols = grid.shape
    return cells.transpose(0, 2, 1, 3, 4).reshape(rows * CELL_H, cols * CELL_W, 3)


def show(args, cv, np):
    title = "ASCII CAM  /  " + ("DEMO (no camera)" if args.demo else "LIVE")
    if args.color:
        title += "  /  COLOR"
    capture = None if args.demo else cv.VideoCapture(args.device)
    started = monotonic()
    try:
        if capture is not None and not capture.isOpened():
            raise SystemExit("Could not open the camera. Check permissions or try: python3 camera.py --demo")
        bank = glyph_bank(cv, np)
        colors = demo_colors(40, COLS, np) if args.demo and args.color else None
        cv.namedWindow(title, cv.WINDOW_AUTOSIZE)
        while True:
            elapsed = monotonic() - started
            if args.demo:
                grid = np.asarray(sample_grid(COLS, 40, elapsed))
            else:
                ok, frame = capture.read()
                if not ok or frame is None:
                    raise SystemExit("No camera frame. Close other camera apps or try --demo.")
                grid, pixels = camera_grid(frame, cv, np)
                colors = pixels if args.color else None
            cv.imshow(title, render_grid(grid, bank, np, colors))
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
    parser.add_argument("--color", action="store_true", help="color each character using the sampled image")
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
