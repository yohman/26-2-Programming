"""ASCII Studio: run camera.py with Python 3. Press Q or Esc to quit."""

from argparse import ArgumentParser
from math import hypot, sin, tau
import sys
from time import monotonic


# 暗い空白から明るい @ まで、画面上でインクの少ない文字から順に並べる。
RAMP = " .',:-;~!/o*sXU0AHQ8&$WM#@"
COLS = 96
PREVIEW_COLS = 48
MIN_COLS, MAX_COLS = 24, 192
CELL_W, CELL_H = 10, 18
MAX_CHARS = 95  # 空白を含む、表示できるASCII文字の種類数。


def level_index(value, levels=len(RAMP)):
    """Translate brightness from 0 to 255 into a glyph index."""
    return value * levels // 256


def sample_grid(cols, rows, phase, levels=len(RAMP)):
    """A moving test face made from synthetic brightness values, with no camera."""

    # カメラは使わず、顔の形を明るさの値だけで作る。
    def brightness(x, y):
        radius = hypot(x, y)
        if radius > 1:
            return 0
        if abs(abs(x) - 0.35) < 0.12 and abs(y + 0.22) < 0.13:
            return 0
        if y > 0.12 and abs(hypot(x, y - 0.02) - 0.5) < 0.09:
            return 0
        return min(255, int(110 + 110 * (1 - radius) + 40 * (1 - y) / 2))

    # 時間に合わせて顔の中心を横にずらす。
    shift = 0.17 * cols * sin(tau * phase / 4)
    return [[level_index(brightness(
                (col + 0.5 - cols / 2 - shift) / (rows * 0.82),
                (row + 0.5 - rows / 2) / (rows * 0.46),
            ), levels) for col in range(cols)] for row in range(rows)]


def preview(cols=PREVIEW_COLS, chars=RAMP):
    # ウィンドウを開かず、1コマ分の文字列だけを返す。
    rows = round(19 * cols / PREVIEW_COLS)
    return "\n".join("".join(chars[index] for index in row).rstrip()
                     for row in sample_grid(cols, rows, 0, len(chars)))


def camera_grid(frame, cv, np, cols=COLS, levels=len(RAMP)):
    # 鏡のように左右を反転し、1文字につき1画素まで縮小する。
    # 文字は縦長なので、行数を調整して映像の縦横比を保つ。
    height, width = frame.shape[:2]
    rows = max(1, round(cols * height / width * CELL_W / CELL_H))
    pixels = cv.resize(cv.flip(frame, 1), (cols, rows), interpolation=cv.INTER_AREA)

    # 明るさで記号を選ぶ。カラー表示用に、縮小後の色も残す。
    # 明るさを掛け算する前に uint16 に変換し、値があふれないようにする。
    gray = cv.cvtColor(pixels, cv.COLOR_BGR2GRAY)
    return level_index(gray.astype(np.uint16), levels), pixels


def glyph_bank(cv, np, custom_chars=None):
    """Rasterize each glyph once and order custom glyphs by ink coverage."""

    # 各記号を同じサイズのマスに一度だけ描き、毎フレーム使い回す。
    chars = RAMP if custom_chars is None else custom_chars
    bank = np.zeros((len(chars), CELL_H, CELL_W), dtype=np.uint8)
    font = cv.FONT_HERSHEY_PLAIN
    for tile, letter in zip(bank, chars):
        (width, _), _ = cv.getTextSize(letter, font, 0.9, 1)
        cv.putText(tile, letter, ((CELL_W - width) // 2, 13),
                   font, 0.9, 255, 1, cv.LINE_AA)

    # 指定した文字は、実際に描いたときにインクが少ない順に並べ直す。
    if custom_chars is not None:
        ink = bank.sum(axis=(1, 2))
        order = sorted(range(len(chars)), key=lambda i: (ink[i], chars[i]))
        chars = "".join(chars[i] for i in order)
        bank = bank[order]
    return chars, bank.astype(np.float32) / 255


def demo_colors(rows, cols, np):
    """A synthetic blue-to-orange color ramp for no-camera mode."""

    # デモでは、カメラの代わりに列ごとに色を作る。OpenCVの色の順番はBGR。
    x = np.linspace(0, 1, cols, dtype=np.float32)
    palette = np.stack((255 * (1 - x), 95 + 100 * np.sin(np.pi * x), 255 * x), axis=-1)
    return np.broadcast_to(palette, (rows, cols, 3))


def render_grid(grid, bank, np, colors=None):
    """Render a fixed grid of glyphs, optionally tinted by the sampled pixels."""
    background = np.array([24, 19, 12], dtype=np.float32)
    if colors is None:
        ink = np.array([178, 255, 160], dtype=np.float32)
    else:

        # 暗い色を少し持ち上げて、プロジェクターでも文字を見やすくする。
        ink = 50 + colors.astype(np.float32)[:, :, None, None, :] * (205 / 255)

    # 記号の形に沿って色を重ね、マスを並べて1枚の画像にする。
    coverage = bank[grid][..., None]
    cells = (background + coverage * (ink - background)).astype(np.uint8)
    rows, cols = grid.shape
    return cells.transpose(0, 2, 1, 3, 4).reshape(rows * CELL_H, cols * CELL_W, 3)


def open_camera(device, cv, *, platform=sys.platform):
    # Windowsでは DirectShow で読めないカメラもあるので、Media Foundation も試す。
    backends = (cv.CAP_DSHOW, cv.CAP_MSMF) if platform == "win32" else (cv.CAP_ANY,)
    for backend in backends:
        capture = cv.VideoCapture()
        frame = None
        try:
            if capture.open(device, backend):
                ok, image = capture.read()
                if ok and image is not None and image.size:
                    frame = image
                    return capture, frame
        except cv.error:
            # この方式で読めなければ、次の方式を試す。
            pass
        finally:
            if frame is None:
                capture.release()
    raise SystemExit("Could not read the camera. Check permissions, close other camera apps, or add --demo.")


def show(args, cv, np):
    title = "ASCII CAM  /  " + ("DEMO (no camera)" if args.demo else "LIVE")
    title += f"  /  {args.width} COLS"
    if args.color:
        title += "  /  COLOR"

    # --demo を指定したときはカメラを開かない。
    capture, frame = (None, None) if args.demo else open_camera(args.device, cv)
    started = monotonic()
    try:
        _, bank = glyph_bank(cv, np, args.chars)
        levels = len(bank)
        demo_rows = round(40 * args.width / COLS)
        colors = demo_colors(demo_rows, args.width, np) if args.demo and args.color else None

        # 高解像度でも画面からはみ出しにくいよう、初めは通常の幅に収める。
        resizable = args.width > COLS
        cv.namedWindow(title, cv.WINDOW_NORMAL if resizable else cv.WINDOW_AUTOSIZE)
        fit_window = resizable

        # 1コマずつ読み取り、文字に変換して、同じウィンドウに表示する。
        while True:
            elapsed = monotonic() - started
            if args.demo:
                grid = np.asarray(sample_grid(args.width, demo_rows, elapsed, levels))
            else:
                if frame is None:
                    ok, frame = capture.read()
                    if not ok or frame is None or not frame.size:
                        raise SystemExit("No camera frame. Close other camera apps or try --demo.")
                grid, pixels = camera_grid(frame, cv, np, args.width, levels)
                frame = None
                colors = pixels if args.color else None
            image = render_grid(grid, bank, np, colors)
            if fit_window:
                cv.resizeWindow(title, COLS * CELL_W, round(image.shape[0] * COLS / args.width))
                fit_window = False
            cv.imshow(title, image)

            # 短く待ちながらウィンドウを更新し、QやEscで終了する。
            if (cv.waitKey(33) & 255) in (27, ord("q"), ord("Q")):
                break
            if args.seconds is not None and elapsed >= args.seconds:
                break
            try:
                if cv.getWindowProperty(title, cv.WND_PROP_VISIBLE) == 0:
                    break
            except cv.error:

                # ウィンドウが閉じられた。
                break
    except KeyboardInterrupt:
        pass
    finally:

        # 正常終了・エラーのどちらでも、カメラとウィンドウを閉じる。
        if capture is not None:
            capture.release()
        cv.destroyAllWindows()


def main():
    # ファイル名の後ろに書いたオプションを読み取る。
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="animate a test face without using the camera")
    parser.add_argument("--color", action="store_true", help="color each character using the sampled image")
    parser.add_argument("--width", type=int, metavar="COLUMNS",
                        help=f"ASCII columns, {MIN_COLS}-{MAX_COLS} (default: {COLS}; preview: {PREVIEW_COLS})")
    parser.add_argument("--chars", metavar="CHARS",
                        help="choose printable ASCII characters, sorted by ink coverage (e.g. ~=-*:)")
    parser.add_argument("--preview", action="store_true",
                        help="print one sample frame (OpenCV is only needed with --chars)")
    parser.add_argument("--device", type=int, default=0, help="camera index (default: 0)")
    parser.add_argument("--seconds", type=float, help="close automatically after this many seconds")
    args = parser.parse_args()

    # 文字数を増やすと細部が見えるが、1コマの描画に時間がかかる。
    if args.width is not None and not MIN_COLS <= args.width <= MAX_COLS:
        parser.error(f"--width must be between {MIN_COLS} and {MAX_COLS}")

    # 空白や記号は使えるが、改行やタブなどは表示する文字に使えない。
    if args.chars is not None and (not 1 <= len(args.chars) <= MAX_CHARS
                                 or any(not " " <= char <= "~" for char in args.chars)):
        parser.error(f"--chars needs 1 to {MAX_CHARS} printable ASCII characters")

    # 標準の文字でテキストを確認するだけなら、OpenCVは不要。
    if args.preview and args.chars is None:
        print(preview(args.width or PREVIEW_COLS))
        return
    try:
        import cv2 as cv
        import numpy as np
    except ImportError as exc:
        python = "python" if sys.platform == "win32" else "python3"
        raise SystemExit(f'Install the GUI version of OpenCV: {python} -m pip install "opencv-python<5"') from exc

    # 文字を指定したプレビューでは、実際の表示フォントで濃さを測る。
    if args.preview:
        chars, _ = glyph_bank(cv, np, args.chars)
        print(preview(args.width or PREVIEW_COLS, chars))
        return
    if args.width is None:
        args.width = COLS
    if hasattr(cv, "currentUIFramework") and not cv.currentUIFramework():
        raise SystemExit("This Python has a headless OpenCV build. Use opencv-python, not opencv-python-headless.")
    show(args, cv, np)


if __name__ == "__main__":
    main()
