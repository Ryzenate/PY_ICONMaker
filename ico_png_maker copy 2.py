import math
import os
from PIL import Image, ImageDraw


def draw_joined_nf(draw, size, stroke_w, top, bottom, n_left, center_pillar, f_right, fill_color):
    """Manually draws the perfectly fused NF glyph geometry."""
    draw.rectangle([n_left, top, n_left + stroke_w, bottom], fill=fill_color)
    draw.rectangle([center_pillar, top, center_pillar + stroke_w, bottom], fill=fill_color)

    diagonal_points = [
        (n_left + stroke_w, top),
        (center_pillar, bottom - stroke_w // 2),
        (center_pillar, bottom),
        (n_left + stroke_w, top + stroke_w // 2),
    ]
    draw.polygon(diagonal_points, fill=fill_color)

    draw.rectangle([center_pillar + stroke_w, top, f_right, top + stroke_w], fill=fill_color)
    mid_y = top + int((bottom - top) * 0.35)
    draw.rectangle([center_pillar + stroke_w, mid_y, f_right - 15, mid_y + stroke_w], fill=fill_color)


def draw_background(draw, size, bg_type, bg_color, border_color=None):
    """Draw a background shape for the icon."""
    if bg_type == "rounded":
        radius = 40
        draw.rounded_rectangle([10, 10, size - 10, size - 10], radius=radius, fill=bg_color)
    elif bg_type == "circle":
        draw.ellipse([10, 10, size - 10, size - 10], fill=bg_color)
    elif bg_type == "bordered":
        radius = 40
        draw.rounded_rectangle([10, 10, size - 10, size - 10], radius=radius, fill=bg_color, outline=border_color, width=6)
    elif bg_type == "triangle":
        points = [(size // 2, 18), (size - 18, size - 18), (18, size - 18)]
        draw.polygon(points, fill=bg_color)
    elif bg_type == "diamond":
        points = [(size // 2, 18), (size - 18, size // 2), (size // 2, size - 18), (18, size // 2)]
        draw.polygon(points, fill=bg_color)
    elif bg_type == "hexagon":
        points = [
            (size // 2, 18),
            (size - 36, size // 4),
            (size - 36, size * 3 // 4),
            (size // 2, size - 18),
            (36, size * 3 // 4),
            (36, size // 4),
        ]
        draw.polygon(points, fill=bg_color)
    elif bg_type == "star":
        inner = 70
        outer = 110
        points = []
        for angle in range(0, 360, 72):
            radians = angle * math.pi / 180
            x = size // 2 + int(outer * 1.0 * math.cos(radians))
            y = size // 2 + int(outer * 1.0 * math.sin(radians))
            points.append((x, y))
            radians = (angle + 36) * math.pi / 180
            x = size // 2 + int(inner * 1.0 * math.cos(radians))
            y = size // 2 + int(inner * 1.0 * math.sin(radians))
            points.append((x, y))
        draw.polygon(points, fill=bg_color)


def generate_icon_variant(name, bg_type, bg_color, fg_color, border_color=None):
    """Generates a high-res master image and saves both .png and multi-size .ico."""
    size = 256
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    draw_background(draw, size, bg_type, bg_color, border_color)

    stroke_w = int(size * 0.12)
    top = int(size * 0.23)
    bottom = int(size * 0.80)
    n_left = int(size * 0.15)
    center_pillar = int(size * 0.43)
    f_right = int(size * 0.80)

    draw_joined_nf(draw, size, stroke_w, top, bottom, n_left, center_pillar, f_right, fg_color)

    os.makedirs("output_icons3", exist_ok=True)
    png_path = f"output_icons3/{name}.png"
    ico_path = f"output_icons3/{name}.ico"

    image.save(png_path, format="PNG")

    icon_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    image.save(ico_path, format="ICO", sizes=icon_sizes, bitmap_format="bmp")


if __name__ == "__main__":
    DARK_BG = (30, 30, 30, 255)
    LIGHT_BG = (240, 240, 240, 255)
    NOTIF_RED = (225, 45, 45, 255)
    WHITE = (255, 255, 255, 255)
    CLEAR = (0, 0, 0, 0)

    # Keep the original set, then add 10 more mixed-style variants.
    styles = [
        ["nf_dark_standard", "rounded", DARK_BG, WHITE],
        ["nf_dark_reversed", "rounded", WHITE, DARK_BG],
        ["nf_dark_notif", "rounded", NOTIF_RED, WHITE],

        ["nf_light_standard", "rounded", LIGHT_BG, DARK_BG],
        ["nf_light_reversed", "rounded", DARK_BG, LIGHT_BG],
        ["nf_light_notif", "rounded", NOTIF_RED, LIGHT_BG],

        ["nf_flat_dark", "transparent", CLEAR, DARK_BG],
        ["nf_flat_white", "transparent", CLEAR, WHITE],
        ["nf_flat_notif", "transparent", CLEAR, NOTIF_RED],

        ["nf_circle_dark", "circle", DARK_BG, WHITE],
        ["nf_border_notif", "bordered", DARK_BG, NOTIF_RED, NOTIF_RED],

        ["nf_teal_triangle", "triangle", (8, 145, 145, 255), (252, 252, 252, 255)],
        ["nf_orange_diamond", "diamond", (255, 127, 80, 255), (18, 31, 52, 255)],
        ["nf_purple_hexagon", "hexagon", (128, 90, 213, 255), (232, 240, 255, 255)],
        ["nf_cyan_circle", "circle", (0, 180, 216, 255), (7, 33, 60, 255)],
        ["nf_lime_rounded", "rounded", (136, 216, 0, 255), (40, 50, 65, 255)],
        ["nf_blue_border", "bordered", (30, 60, 160, 255), (255, 200, 70, 255), (255, 200, 70, 255)],
        ["nf_magenta_star", "star", (202, 57, 146, 255), (255, 245, 210, 255)],
        ["nf_gold_triangle", "triangle", (212, 175, 55, 255), (48, 35, 22, 255)],
        ["nf_mint_diamond", "diamond", (92, 198, 149, 255), (26, 47, 70, 255)],
        ["nf_navy_hexagon", "hexagon", (18, 41, 75, 255), (255, 154, 87, 255)],
    ]

    print("Generating icon matrix...")
    for config in styles:
        border = config[4] if len(config) > 4 else None
        generate_icon_variant(config[0], config[1], config[2], config[3], border)

    print("\nGeneration complete! Check the 'output_icons' directory for your assets.")