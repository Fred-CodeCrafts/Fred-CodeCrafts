"""Regenerate the profile GIFs; parrot frames derive from terminal-parrot (MIT)."""

from math import cos, pi, sin, sqrt
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"

DONUT_FRAMES = 112
DONUT_FRAME_DURATION_MS = 55
DONUT_COLS = 70
DONUT_ROWS = 28
DONUT_CELL_WIDTH = 9
DONUT_CELL_HEIGHT = 15
DONUT_CHARS = ".,-~:;=!*#$@"
ICING_COLOR = (244, 91, 174)
DOUGH_COLOR = (235, 157, 77)
SPRINKLE_COLORS = (
    (91, 230, 255),
    (255, 232, 112),
    (183, 145, 255),
    (255, 255, 255),
    (255, 130, 111),
)
SPRINKLE_CHARS = ("*", "+", "x", ".", "/")
GIST_URL = "https://gist.github.com/Fred-CodeCrafts/1a6f6706da353c8d86fc86cd50379560"

PARROT_FRAMES = 10
PARROT_FRAME_DURATION_MS = 100
PARROT_FRAME_DIR = Path(__file__).parent / "parrot_frames"
PARROT_SHADES = {
    ".": 0.36,
    ",": 0.42,
    "'": 0.45,
    ":": 0.50,
    ";": 0.56,
    "c": 0.62,
    "l": 0.68,
    "o": 0.73,
    "d": 0.79,
    "k": 0.86,
    "x": 0.88,
    "0": 0.90,
    "K": 0.90,
    "N": 0.92,
    "O": 0.94,
    "X": 0.96,
}
PARROT_COLOR_STOPS = (
    (0, (59, 130, 246)),
    (14, (34, 211, 238)),
    (27, (52, 211, 153)),
    (39, (163, 230, 53)),
    (49, (251, 146, 60)),
)


def load_monospace_font():
    candidates = (
        Path("C:/Windows/Fonts/consola.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"),
        Path("/usr/share/fonts/truetype/liberation2/LiberationMono-Regular.ttf"),
    )
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), 14)
    return ImageFont.load_default(size=14)


def render_donut_frame(frame, tilt, font, sprinkles=False):
    cols, rows = DONUT_COLS, DONUT_ROWS
    cell_width, cell_height = DONUT_CELL_WIDTH, DONUT_CELL_HEIGHT
    size = (cols * cell_width, rows * cell_height)
    a = 2 * pi * frame / DONUT_FRAMES
    b = 4 * pi * frame / DONUT_FRAMES
    ca, sa, cb, sb = cos(a), sin(a), cos(b), sin(b)
    ct, st = cos(tilt), sin(tilt)
    z_buffer = [[0.0] * cols for _ in range(rows)]
    cells = [[None] * cols for _ in range(rows)]
    sprinkle_candidates = []
    light = (-0.35, -0.45, 0.82)
    light_length = sqrt(sum(component * component for component in light))
    light = tuple(component / light_length for component in light)
    r1, r2 = 1.0, 2.0
    camera, focal = 7.5, 320.0
    samples_theta, samples_phi = 84, 168

    for ti in range(samples_theta):
        theta = 2 * pi * ti / samples_theta
        ctheta, stheta = cos(theta), sin(theta)
        for phi_index in range(samples_phi):
            phi = 2 * pi * phi_index / samples_phi
            cphi, sphi = cos(phi), sin(phi)
            ring = r2 + r1 * ctheta
            px, py, pz = ring * cphi, ring * sphi, r1 * stheta
            nx, ny, nz = ctheta * cphi, ctheta * sphi, stheta

            py, pz = py * ct - pz * st, py * st + pz * ct
            ny, nz = ny * ct - nz * st, ny * st + nz * ct
            py, pz = py * ca - pz * sa, py * sa + pz * ca
            ny, nz = ny * ca - nz * sa, ny * sa + nz * ca
            px, pz = px * cb + pz * sb, -px * sb + pz * cb
            nx, nz = nx * cb + nz * sb, -nx * sb + nz * cb

            inverse_depth = 1.0 / (camera - pz)
            x = int(cols / 2 + focal * px * inverse_depth / cell_width)
            y = int(rows / 2 - focal * py * inverse_depth * 0.58 / cell_width)
            if not (0 <= x < cols and 0 <= y < rows):
                continue
            if inverse_depth <= z_buffer[y][x]:
                continue

            z_buffer[y][x] = inverse_depth
            diffuse = max(0.0, nx * light[0] + ny * light[1] + nz * light[2])
            brightness = 0.16 + 0.84 * diffuse
            shade = min(len(DONUT_CHARS) - 1, int(brightness * (len(DONUT_CHARS) - 1)))
            color_base = ICING_COLOR if stheta > 0.12 else DOUGH_COLOR
            factor = 0.28 + brightness * 0.72
            color = tuple(min(255, int(channel * factor)) for channel in color_base)
            cells[y][x] = (DONUT_CHARS[shade], color)
            is_sprinkle_sample = (
                sprinkles
                and stheta > 0.12
                and ti % 4 == 1
                and phi_index % 7 == (ti * 3) % 7
            )
            if is_sprinkle_sample:
                sprinkle_candidates.append((x, y, inverse_depth))

    image = Image.new("RGB", size, (9, 12, 22))
    draw = ImageDraw.Draw(image)
    for y, row in enumerate(cells):
        for x, cell in enumerate(row):
            if cell:
                glyph, color = cell
                draw.text((x * cell_width, y * cell_height), glyph, font=font, fill=color)
    if sprinkles:
        sprinkled_cells = set()
        for index, (x, y, depth) in enumerate(sprinkle_candidates):
            if depth < z_buffer[y][x] - 0.015 or (x, y) in sprinkled_cells:
                continue
            sprinkled_cells.add((x, y))
            draw.text(
                (x * cell_width, y * cell_height),
                SPRINKLE_CHARS[index % len(SPRINKLE_CHARS)],
                font=font,
                fill=SPRINKLE_COLORS[index % len(SPRINKLE_COLORS)],
            )
    return image


def quantize_with_sprinkle_palette(frames):
    palette_frame = frames[0].quantize(
        colors=256,
        method=Image.Quantize.MEDIANCUT,
        dither=Image.Dither.NONE,
    )
    palette = palette_frame.getpalette()
    if palette is None:
        raise RuntimeError("Could not build a palette for the sprinkled donut.")

    color_usage = {
        index: count
        for count, index in palette_frame.getcolors(maxcolors=256)
    }
    reserved_indices = sorted(
        range(256),
        key=lambda index: color_usage.get(index, 0),
    )[: len(SPRINKLE_COLORS)]
    for index, color in zip(reserved_indices, SPRINKLE_COLORS):
        palette[index * 3 : index * 3 + 3] = color

    palette_image = Image.new("P", (1, 1))
    palette_image.putpalette(palette)
    return [
        frame.quantize(palette=palette_image, dither=Image.Dither.NONE)
        for frame in frames
    ]


def add_gif_comment(path, text):
    data = path.read_bytes()
    if len(data) < 13 or data[:6] not in (b"GIF87a", b"GIF89a"):
        raise ValueError(f"{path} is not a valid GIF")

    packed_fields = data[10]
    color_table_size = (
        3 * (2 ** ((packed_fields & 0x07) + 1))
        if packed_fields & 0x80
        else 0
    )
    insertion_point = 13 + color_table_size
    if insertion_point > len(data):
        raise ValueError(f"{path} has a truncated global color table")

    comment = text.encode("ascii")
    extension = bytearray((0x21, 0xFE))
    for offset in range(0, len(comment), 255):
        chunk = comment[offset : offset + 255]
        extension.append(len(chunk))
        extension.extend(chunk)
    extension.append(0)
    extension_bytes = bytes(extension)
    if extension_bytes not in data:
        path.write_bytes(
            data[:insertion_point] + extension_bytes + data[insertion_point:]
        )


def generate_donuts():
    font = load_monospace_font()
    for name, tilt, sprinkles in (
        ("donut-glitched.gif", 0.32, False),
        ("donut-calibrated.gif", 0.0, True),
    ):
        frames = [
            render_donut_frame(frame, tilt, font, sprinkles)
            for frame in range(DONUT_FRAMES)
        ]
        if sprinkles:
            frames = quantize_with_sprinkle_palette(frames)
        frames[0].save(
            ASSETS / name,
            save_all=True,
            append_images=frames[1:],
            duration=DONUT_FRAME_DURATION_MS,
            loop=0,
            optimize=not sprinkles,
        )
        add_gif_comment(ASSETS / name, f"Gist: {GIST_URL}")


def parrot_color(column, character):
    shade = PARROT_SHADES[character]
    for (left_x, left_color), (right_x, right_color) in zip(
        PARROT_COLOR_STOPS,
        PARROT_COLOR_STOPS[1:],
    ):
        if column <= right_x:
            position = (column - left_x) / (right_x - left_x)
            factor = 0.45 + 0.55 * shade
            return tuple(
                int((left + (right - left) * position) * factor)
                for left, right in zip(left_color, right_color)
            )
    return PARROT_COLOR_STOPS[-1][1]


def render_parrot_frame(frame):
    width, height = DONUT_COLS * DONUT_CELL_WIDTH, DONUT_ROWS * DONUT_CELL_HEIGHT
    font = load_monospace_font()
    image = Image.new("RGB", (width, height), (11, 14, 22))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((8, 8, width - 9, height - 9), radius=8, outline="#293447", width=2)
    draw.ellipse((20, 18, 30, 28), fill="#ff5f57")
    draw.ellipse((38, 18, 48, 28), fill="#febc2e")
    draw.ellipse((56, 18, 66, 28), fill="#28c840")
    draw.text((82, 13), "terminal", font=font, fill="#94a3b8")
    draw.line((10, 40, width - 11, 40), fill="#293447", width=1)
    draw.text((22, 52), "$ curl parrot.live", font=font, fill="#7ee787")

    frame_lines = (PARROT_FRAME_DIR / f"{frame}.txt").read_text(encoding="utf-8").splitlines()
    for row, line in enumerate(frame_lines):
        for column, character in enumerate(line):
            if character in PARROT_SHADES:
                draw.text(
                    (22 + column * DONUT_CELL_WIDTH, 86 + row * DONUT_CELL_HEIGHT),
                    character,
                    font=font,
                    fill=parrot_color(column, character),
                )
    draw.text((22, height - 39), "Press Ctrl+C to quit", font=font, fill="#8b949e")
    return image


def generate_parrot():
    frames = [render_parrot_frame(frame) for frame in range(PARROT_FRAMES)]
    frames[0].save(
        ASSETS / "parrot-live.gif",
        save_all=True,
        append_images=frames[1:],
        duration=PARROT_FRAME_DURATION_MS,
        loop=0,
        optimize=True,
    )


if __name__ == "__main__":
    ASSETS.mkdir(parents=True, exist_ok=True)
    generate_donuts()
    generate_parrot()
