"""Draw the illustrations of the university demo.

Run it with ``uv run --with pillow python scripts/draw_university_images.py``.
"""

from math import cos
from math import pi
from math import sin
from pathlib import Path
from random import Random

from PIL import Image
from PIL import ImageDraw
from PIL import ImageFont


TARGET = Path(__file__).parents[1] / "src/plone/blicca/distribution/university/images"
WIDTH, HEIGHT = 1200, 750
# Shapes are drawn larger and scaled down, which smooths their edges.
FACTOR = 2

INK = "#12303f"
PAPER = "#f4efe4"
SUN = "#f2b441"
BRICK = "#c8553d"
RIVER = "#5fa8b8"
DEEP_RIVER = "#4a8fa0"
LEAF = "#4f7f5b"
MOSS = "#2f5d50"
SAND = "#e3d3b3"


class Canvas:
    def __init__(self, background):
        self.image = Image.new("RGB", (WIDTH * FACTOR, HEIGHT * FACTOR), background)
        self.draw = ImageDraw.Draw(self.image)

    @staticmethod
    def _scaled(points):
        return [(x * FACTOR, y * FACTOR) for x, y in points]

    def shape(self, points, fill):
        self.draw.polygon(self._scaled(points), fill=fill)

    def box(self, x, y, width, height, fill, radius=0):
        corners = [x * FACTOR, y * FACTOR, (x + width) * FACTOR, (y + height) * FACTOR]
        self.draw.rounded_rectangle(corners, radius * FACTOR, fill=fill)

    def disc(self, x, y, radius, fill=None, outline=None, stroke=0):
        corners = self._scaled([(x - radius, y - radius), (x + radius, y + radius)])
        self.draw.ellipse(corners, fill=fill, outline=outline, width=stroke * FACTOR)

    def line(self, points, fill, stroke):
        self.draw.line(self._scaled(points), fill=fill, width=stroke * FACTOR, joint="curve")

    def wave(self, y, height, length, phase, fill):
        crest = [(x, y + height * sin(x / length + phase)) for x in range(0, WIDTH + 10, 10)]
        self.shape([(0, HEIGHT), *crest, (WIDTH, HEIGHT)], fill)

    def tree(self, x, y, size, fill):
        self.box(x - size * 0.06, y - size * 0.5, size * 0.12, size * 0.5, INK)
        self.disc(x, y - size * 0.75, size * 0.38, fill)

    def building(self, x, base, width, height, wall, glass, floors, columns):
        self.box(x, base - height, width, height, wall)
        gap_x, gap_y = width / columns, height / floors
        for floor in range(floors):
            for column in range(columns):
                left = x + (column + 0.25) * gap_x
                top = base - height + (floor + 0.28) * gap_y
                self.box(left, top, gap_x * 0.5, gap_y * 0.45, glass)

    def save(self, name):
        small = self.image.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
        small.save(TARGET / f"{name}.jpg", quality=80, optimize=True, progressive=True)


def campus():
    canvas = Canvas("#cfe3e4")
    canvas.disc(930, 190, 90, SUN)
    canvas.wave(430, 30, 210, 0.4, "#9cc2b4")
    canvas.building(90, 560, 230, 210, SAND, INK, 3, 5)
    canvas.building(350, 560, 170, 330, BRICK, PAPER, 5, 3)
    canvas.building(780, 560, 330, 180, PAPER, RIVER, 2, 7)
    canvas.shape([(510, 380), (650, 270), (790, 380)], MOSS)
    canvas.box(520, 380, 260, 180, INK)
    for pillar in range(5):
        canvas.box(534 + pillar * 52, 390, 24, 170, PAPER)
    canvas.wave(570, 8, 120, 0, LEAF)
    canvas.wave(640, 10, 160, 1.2, RIVER)
    canvas.wave(690, 8, 130, 2.6, DEEP_RIVER)
    for x, size in ((60, 130), (335, 100), (775, 90), (1140, 150)):
        canvas.tree(x, 590, size, MOSS)
    canvas.save("campus")


def library():
    canvas = Canvas(INK)
    random = Random(7)
    for shelf in range(4):
        base = 175 + shelf * 178
        x = 40
        while x < WIDTH - 60:
            width = random.choice((22, 28, 34, 42))
            height = random.randint(92, 140)
            colour = random.choice((BRICK, SUN, RIVER, PAPER, LEAF, SAND))
            canvas.box(x, base - height, width, height, colour, 3)
            canvas.box(x, base - height + 18, width, 6, INK)
            x += width + random.choice((3, 3, 5, 46))
        canvas.box(0, base, WIDTH, 14, "#8a5a3c")
    canvas.save("bibliothek")


def lecture_hall():
    canvas = Canvas("#e8dcc4")
    canvas.box(300, 70, 600, 260, INK, 10)
    canvas.line([(360, 250), (480, 180), (600, 210), (720, 120), (840, 150)], SUN, 8)
    benches = (BRICK, "#b34a35", "#9d402e", "#873727", "#712e21")
    for row, bench in enumerate(benches):
        y = 420 + row * 72
        left, right = 190 - row * 48, WIDTH - 190 + row * 48
        seats = 9 + row
        for seat in range(seats):
            x = left + (seat + 0.5) * (right - left) / seats
            if (seat * 7 + row * 5) % 4:
                colour = (MOSS, RIVER, INK, SUN)[(seat + row) % 4]
                canvas.disc(x, y - 10, 17 + row * 2, colour)
        canvas.shape([(left, y), (right, y), (right + 40, y + 48), (left - 40, y + 48)], bench)
    canvas.save("hoersaal")


def laboratory():
    canvas = Canvas("#dbe9ea")
    canvas.box(0, 590, WIDTH, 160, MOSS)
    flasks = ((230, 1.0, BRICK), (480, 1.35, SUN), (760, 1.1, RIVER), (990, 0.85, LEAF))
    for index, (x, size, colour) in enumerate(flasks):
        width, height, neck = 95 * size, 250 * size, 24 * size
        glass = [(neck, height), (neck, height * 0.62), (width, 0)]
        liquid = [(width * 0.6, height * 0.25), (width * 0.92, 8)]
        for outline, fill in ((glass, PAPER), (liquid, colour)):
            right = [(x + across, 590 - up) for across, up in outline]
            left = [(x - across, 590 - up) for across, up in reversed(outline)]
            canvas.shape(right + left, fill)
        for bubble in range(4):
            up = height * 0.34 + bubble * 34 * size
            canvas.disc(x + 14 * sin(bubble * 2 + index), 590 - up, 9 - bubble, colour)
    canvas.save("labor")


def science():
    canvas = Canvas("#1c3f5a")
    for index, radius in enumerate((90, 165, 245, 330)):
        canvas.disc(600, 375, radius, outline="#5f8aa5", stroke=4)
        for planet in range(index + 1):
            angle = index * 1.3 + planet * 2 * pi / (index + 1)
            x, y = 600 + radius * cos(angle), 375 + radius * sin(angle)
            canvas.disc(x, y, 16 + index * 4, (SUN, BRICK, PAPER, RIVER)[(index + planet) % 4])
    canvas.disc(600, 375, 44, SUN)
    canvas.save("naturwissenschaften")


def computing():
    canvas = Canvas("#173a37")
    random = Random(11)
    nodes = [
        (130 + column * 188 + random.randint(-35, 35), 125 + row * 165 + random.randint(-30, 30))
        for row in range(4)
        for column in range(6)
    ]
    for index, node in enumerate(nodes):
        for step in (1, 6, 7):
            ends_row = step != 6 and index % 6 == 5
            if index + step < len(nodes) and not ends_row:
                canvas.line([node, nodes[index + step]], "#4d8279", 4)
    for index, (x, y) in enumerate(nodes):
        canvas.disc(x, y, (18, 26, 13, 34)[index % 4], (SUN, PAPER, RIVER, BRICK)[index % 4])
    canvas.save("informatik")


def engineering():
    canvas = Canvas("#f1d9b5")
    canvas.disc(250, 210, 80, BRICK)
    canvas.wave(520, 22, 190, 1.0, "#b98f63")
    for tower in (330, 870):
        canvas.box(tower - 14, 130, 28, 520, INK)
        for cable in range(1, 9):
            for side in (-1, 1):
                canvas.line([(tower, 150 + cable * 9), (tower + side * cable * 33, 470)], INK, 3)
    canvas.box(0, 465, WIDTH, 26, BRICK)
    canvas.wave(600, 12, 140, 0.2, RIVER)
    canvas.wave(665, 10, 110, 1.7, DEEP_RIVER)
    canvas.save("ingenieurwissenschaften")


def medicine():
    canvas = Canvas("#f6e3da")
    for x, y, radius in ((180, 170, 120), (980, 560, 170), (900, 150, 70), (300, 620, 80)):
        canvas.disc(x, y, radius, "#eec4b3")
        canvas.disc(x, y, radius * 0.42, "#e09a82")
    pulse = [(0, 390), (330, 390), (390, 330), (440, 390), (500, 390), (550, 150), (620, 600)]
    pulse += [(680, 390), (770, 390), (820, 340), (870, 390), (WIDTH, 390)]
    canvas.line(pulse, BRICK, 16)
    canvas.save("medizin")


def law():
    canvas = Canvas("#dfe4e0")
    canvas.shape([(210, 270), (600, 90), (990, 270)], INK)
    canvas.disc(600, 208, 30, SUN)
    canvas.box(210, 270, 780, 40, SAND)
    canvas.box(230, 310, 740, 270, MOSS)
    for pillar in range(6):
        x = 250 + pillar * 131
        canvas.box(x, 310, 44, 270, PAPER)
        canvas.box(x - 10, 310, 64, 18, SAND)
        canvas.box(x - 10, 562, 64, 18, SAND)
    for step, colour in enumerate(("#b8c0b9", "#a3ada5", "#8d9990")):
        canvas.box(190 - step * 40, 580 + step * 40, 820 + step * 80, 40, colour)
    canvas.box(0, 700, WIDTH, 50, MOSS)
    canvas.save("rechtswissenschaft")


def economics():
    canvas = Canvas("#e9efe3")
    for index, height in enumerate((130, 190, 170, 260, 320, 300, 410)):
        colour = (LEAF, MOSS, SUN)[index % 3]
        canvas.box(120 + index * 140, 640 - height, 96, height, colour, 6)
    trend = [(168, 450), (308, 400), (448, 420), (588, 320), (728, 250), (868, 270), (1008, 140)]
    canvas.line(trend, BRICK, 10)
    for x, y in trend:
        canvas.disc(x, y, 15, PAPER, BRICK, 7)
    canvas.box(80, 640, 1040, 10, INK)
    canvas.save("wirtschaft")


def humanities():
    canvas = Canvas("#6b2f3a")
    pages = ("#943d33", BRICK, "#dd8f43", SUN, "#d8bd8f", SAND, PAPER)
    for index, page in enumerate(pages):
        spread, top = 462 - index * 50, 130 + index * 42
        for side in (1, -1):
            canvas.shape(
                [
                    (600, 610),
                    (600, top + 50),
                    (600 + side * spread * 0.5, top),
                    (600 + side * spread, top + 34),
                    (600 + side * spread, 560),
                ],
                page,
            )
    canvas.box(110, 610, 980, 22, INK, 8)
    canvas.save("geisteswissenschaften")


def social_sciences():
    canvas = Canvas("#23464f")
    circles = ((410, 330, 190, BRICK), (640, 280, 150, SUN), (800, 440, 180, RIVER))
    circles += ((560, 520, 130, PAPER), (250, 520, 90, LEAF), (990, 250, 80, SAND))
    for x, y, radius, colour in circles:
        mask = Image.new("L", canvas.image.size)
        corners = [(x - radius) * FACTOR, (y - radius) * FACTOR]
        corners += [(x + radius) * FACTOR, (y + radius) * FACTOR]
        ImageDraw.Draw(mask).ellipse(corners, fill=205)
        canvas.image.paste(colour, (0, 0, *canvas.image.size), mask)
    canvas.save("sozialwissenschaften")


def environment():
    canvas = Canvas("#fbe7c0")
    canvas.disc(840, 220, 110, SUN)
    canvas.wave(330, 55, 230, 0.8, "#c2d3b1")
    canvas.wave(420, 48, 180, 2.4, "#8fb38d")
    canvas.wave(510, 38, 210, 4.0, LEAF)
    canvas.wave(600, 26, 150, 0.6, MOSS)
    canvas.wave(680, 10, 120, 2.0, RIVER)
    for x, y, size in ((160, 610, 150), (260, 620, 110), (930, 590, 170), (1060, 600, 120)):
        canvas.tree(x, y, size, "#1f463c")
    canvas.save("umwelt")


def logo():
    scale = 4
    image = Image.new("RGBA", (480 * scale, 96 * scale))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle([0, 0, 96 * scale, 96 * scale], 14 * scale, fill=INK)
    draw.polygon([(x * scale, y * scale) for x, y in ((14, 40), (48, 14), (82, 40))], fill=SUN)
    for column in range(3):
        left = (22 + column * 20) * scale
        draw.rectangle([left, 44 * scale, left + 12 * scale, 62 * scale], fill=PAPER)
    for row, colour in enumerate((RIVER, DEEP_RIVER)):
        crest = [
            (x * scale, (71 + row * 9 + 2.5 * sin(x / 6 + row)) * scale) for x in range(14, 83)
        ]
        draw.line(crest, fill=colour, width=5 * scale, joint="curve")
    fonts = "/usr/share/fonts/opentype/urw-base35/NimbusSans"
    small = ImageFont.truetype(f"{fonts}-Regular.otf", 26 * scale)
    large = ImageFont.truetype(f"{fonts}-Bold.otf", 42 * scale)
    place = (112 * scale, 38 * scale)
    draw.text((114 * scale, 10 * scale), "Universität", INK, small)
    draw.text(place, "Auenstadt", INK, large)
    width = int(draw.textbbox(place, "Auenstadt", large)[2]) + 4 * scale
    image = image.crop((0, 0, width, 96 * scale))
    image = image.resize((width // scale, 96), Image.Resampling.LANCZOS)
    image.quantize(64, method=Image.Quantize.FASTOCTREE).save(TARGET / "logo.png", optimize=True)


MOTIFS = (
    campus,
    library,
    lecture_hall,
    laboratory,
    science,
    computing,
    engineering,
    medicine,
    law,
    economics,
    humanities,
    social_sciences,
    environment,
    logo,
)


if __name__ == "__main__":
    TARGET.mkdir(parents=True, exist_ok=True)
    for draw_motif in MOTIFS:
        draw_motif()
