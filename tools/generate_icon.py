from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "iwasking.ico"
PREVIEW = ROOT / "assets" / "iwasking.png"
PACKAGE_OUTPUT = ROOT / "src" / "iwasking_mouseclick" / "assets" / "iwasking.ico"


def main() -> None:
    scale = 4
    size = 256 * scale
    royal_deep = "#11162A"
    royal_soft = "#273150"
    brass = "#C4A45E"
    ivory = "#F7F4EC"

    image = Image.new("RGBA", (size, size), royal_deep)
    draw = ImageDraw.Draw(image)

    # Quiet inset frame gives the small icon a precise, tailored edge.
    inset = 18 * scale
    draw.rounded_rectangle(
        (inset, inset, size - inset, size - inset),
        radius=38 * scale,
        fill=royal_soft,
        outline=brass,
        width=4 * scale,
    )

    # Three coordinate nodes form a compact crown.
    points = [
        (65 * scale, 105 * scale),
        (93 * scale, 70 * scale),
        (128 * scale, 104 * scale),
        (163 * scale, 70 * scale),
        (191 * scale, 105 * scale),
        (180 * scale, 132 * scale),
        (76 * scale, 132 * scale),
    ]
    draw.line(points + [points[0]], fill=brass, width=9 * scale, joint="curve")
    for x, y in (points[1], points[2], points[3]):
        radius = 7 * scale
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=ivory)

    # A single geometric K is the author mark, not extra decoration.
    stroke = 10 * scale
    draw.line(
        [(99 * scale, 151 * scale), (99 * scale, 204 * scale)],
        fill=ivory,
        width=stroke,
    )
    draw.line(
        [(103 * scale, 180 * scale), (153 * scale, 149 * scale)],
        fill=ivory,
        width=stroke,
    )
    draw.line(
        [(116 * scale, 172 * scale), (158 * scale, 205 * scale)],
        fill=ivory,
        width=stroke,
    )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    PACKAGE_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    image = image.resize((256, 256), Image.Resampling.LANCZOS)
    image.save(PREVIEW, format="PNG")
    icon_sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    for destination in (OUTPUT, PACKAGE_OUTPUT):
        image.save(destination, format="ICO", sizes=icon_sizes)
    print(OUTPUT)


if __name__ == "__main__":
    main()
