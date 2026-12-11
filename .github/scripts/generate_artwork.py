"""Regenerate the profile's animated donut and parrot GIFs."""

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

PARROT_FRAMES = 20
PARROT_FRAME_DURATION_MS = 80
PARROT_SIZE = 180
PARROT_SCALE = 3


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


def render_donut_frame(frame, tilt, font):
    cols, rows = DONUT_COLS, DONUT_ROWS
    cell_width, cell_height = DONUT_CELL_WIDTH, DONUT_CELL_HEIGHT
    size = (cols * cell_width, rows * cell_height)
    a = 2 * pi * frame / DONUT_FRAMES
    b = 4 * pi * frame / DONUT_FRAMES
    ca, sa, cb, sb = cos(a), sin(a), cos(b), sin(b)
    ct, st = cos(tilt), sin(tilt)
    z_buffer = [[0.0] * cols for _ in range(rows)]
    cells = [[None] * cols for _ in range(rows)]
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

    image = Image.new("RGB", size, (9, 12, 22))
    draw = ImageDraw.Draw(image)
    for y, row in enumerate(cells):
        for x, cell in enumerate(row):
            if cell:
                glyph, color = cell
                draw.text((x * cell_width, y * cell_height), glyph, font=font, fill=color)
    return image


def generate_donuts():
    font = load_monospace_font()
    for name, tilt in (("donut-glitched.gif", 0.32), ("donut-calibrated.gif", 0.0)):
        frames = [render_donut_frame(frame, tilt, font) for frame in range(DONUT_FRAMES)]
        frames[0].save(
            ASSETS / name,
            save_all=True,
            append_images=frames[1:],
            duration=DONUT_FRAME_DURATION_MS,
            loop=0,
            optimize=True,
        )


def rotate_points(points, pivot, angle):
    angle = angle * pi / 180
    cosine, sine = cos(angle), sin(angle)
    px, py = pivot
    return [
        (
            px + (x - px) * cosine - (y - py) * sine,
            py + (x - px) * sine + (y - py) * cosine,
        )
        for x, y in points
    ]


def render_parrot_frame(frame):
    size = PARROT_SIZE
    scale = PARROT_SCALE
    bob = 2 * sin(2 * pi * frame / PARROT_FRAMES)
    image = Image.new("RGBA", (size * scale, size * scale), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    def point(x, y):
        return (round(x * scale), round((y + bob) * scale))

    def polygon(points, fill, outline="#183b35", width=2):
        draw.polygon([point(x, y) for x, y in points], fill=fill)
        if outline:
            draw.line([point(x, y) for x, y in points + [points[0]]], fill=outline, width=width * scale)

    def ellipse(box, fill, outline="#183b35", width=2):
        left, top = point(box[0], box[1])
        right, bottom = point(box[2], box[3])
        draw.ellipse(
            (left, top, right, bottom),
            fill=fill,
            outline=outline,
            width=width * scale,
        )

    def line(points, fill, width=2):
        draw.line([point(x, y) for x, y in points], fill=fill, width=width * scale)

    polygon([(82, 111), (36, 137), (43, 148), (91, 131)], "#26b7cb")
    polygon([(84, 117), (43, 150), (52, 159), (96, 134)], "#31c77c")
    polygon([(88, 121), (60, 160), (70, 166), (101, 137)], "#367be0")

    ellipse((61, 70, 132, 145), "#25b974", width=3)

    wing_pivot = (87, 94)
    wing = [(87, 83), (67, 61), (46, 60), (34, 81), (46, 105), (77, 117), (97, 103)]
    wing_angle = -25 + 38 * sin(2 * pi * frame / PARROT_FRAMES)
    rotated_wing = rotate_points(wing, wing_pivot, wing_angle)
    polygon(rotated_wing, "#12a89c", width=3)
    for feather_end in ((48, 73), (48, 84), (54, 96)):
        rotated_line = rotate_points([wing_pivot, feather_end], wing_pivot, wing_angle)
        line(rotated_line, "#65e0b0", width=2)

    ellipse((76, 97, 119, 137), "#a5df4b", outline=None)
    ellipse((94, 31, 151, 89), "#34c77d", width=3)
    ellipse((113, 52, 147, 83), "#ffe05c", outline=None)

    ellipse((129, 43, 142, 56), "#ffffff", outline="#183b35", width=2)
    ellipse((134, 46, 140, 53), "#162d37", outline=None)
    ellipse((136, 47, 138, 49), "#ffffff", outline=None)

    polygon([(146, 56), (171, 64), (149, 72)], "#ffb52e", width=2)
    polygon([(149, 71), (165, 72), (151, 81)], "#e87527", width=2)
    line([(104, 138), (102, 150), (95, 153)], "#e87527", width=3)
    line([(119, 137), (121, 149), (129, 152)], "#e87527", width=3)
    line([(95, 153), (104, 153)], "#e87527", width=3)
    line([(121, 152), (131, 152)], "#e87527", width=3)

    return image.resize((size, size), Image.Resampling.LANCZOS)


def generate_parrot():
    rgba_frames = [render_parrot_frame(frame) for frame in range(PARROT_FRAMES)]
    palette = rgba_frames[0].convert("RGB").quantize(
        colors=255,
        method=Image.Quantize.MEDIANCUT,
    )
    palette_values = palette.getpalette()
    palette_values.extend([0] * (768 - len(palette_values)))
    palette_values[255 * 3 : 255 * 3 + 3] = [0, 0, 0]
    palette.putpalette(palette_values)

    frames = []
    for rgba in rgba_frames:
        frame = rgba.convert("RGB").quantize(
            palette=palette,
            dither=Image.Dither.NONE,
        )
        frame.putpalette(palette_values)
        transparent = rgba.getchannel("A").point(lambda alpha: 255 if alpha < 128 else 0)
        frame.paste(255, mask=transparent)
        frames.append(frame)

    frames[0].save(
        ASSETS / "parrot-live.gif",
        save_all=True,
        append_images=frames[1:],
        duration=PARROT_FRAME_DURATION_MS,
        loop=0,
        optimize=True,
        transparency=255,
        disposal=2,
    )


if __name__ == "__main__":
    ASSETS.mkdir(parents=True, exist_ok=True)
    generate_donuts()
    generate_parrot()
