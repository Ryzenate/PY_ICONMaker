import math
import os
from PIL import Image, ImageDraw


def draw_joined_nf(draw, size, stroke_w, top, bottom, n_left, center_pillar, f_right, fill_color):
    """Manually draws the perfectly fused NF glyph geometry."""
    vertical_w = stroke_w

    draw.rectangle([n_left, top, n_left + stroke_w, bottom], fill=fill_color)
    draw.rectangle([center_pillar, top, center_pillar + vertical_w, bottom], fill=fill_color)

    diagonal_points = [
        (n_left + stroke_w, top),
        (center_pillar + vertical_w, bottom - int(stroke_w * 1.4)),
        (center_pillar + vertical_w, bottom),
        (n_left + stroke_w, top + int(stroke_w * 1.4)),
    ]
    draw.polygon(diagonal_points, fill=fill_color)

    draw.rectangle([center_pillar + vertical_w, top, f_right, top + stroke_w], fill=fill_color)
    mid_y = top + int((bottom - top) * 0.42)
    bar_w = max(int(stroke_w * 0.8), 8)
    draw.rectangle([center_pillar + vertical_w, mid_y, f_right - 10, mid_y + bar_w], fill=fill_color)


def get_frame_border_color(bg_color):
    """Choose a contrasting frame border color for better visibility."""
    r, g, b, _ = bg_color
    brightness = (r * 0.299 + g * 0.587 + b * 0.114)
    return (30, 30, 30, 255) if brightness > 180 else (245, 245, 245, 255)


def draw_frame_border(draw, size, border_color):
    """Draw a thin border around the icon frame for tray visibility."""
    draw.rounded_rectangle([12, 12, size - 12, size - 12], radius=20, outline=border_color, width=2)


def draw_background(draw, size, bg_type, bg_color, border_color=None):
    """Draw a background shape for the icon."""
    if bg_type == "rounded":
        radius = 40
        draw.rounded_rectangle([18, 18, size - 18, size - 18], radius=radius, fill=bg_color)
    elif bg_type == "circle":
        draw.ellipse([18, 18, size - 18, size - 18], fill=bg_color)
    elif bg_type == "bordered":
        radius = 40
        draw.rounded_rectangle([18, 18, size - 18, size - 18], radius=radius, fill=bg_color, outline=border_color, width=6)
    elif bg_type == "squircle":
        draw.rounded_rectangle([18, 18, size - 18, size - 18], radius=56, fill=bg_color)
    elif bg_type == "octagon":
        points = [
            (size // 2, 18),
            (size - 46, 46),
            (size - 18, size // 2),
            (size - 46, size - 46),
            (size // 2, size - 18),
            (46, size - 46),
            (18, size // 2),
            (46, 46),
        ]
        draw.polygon(points, fill=bg_color)
    elif bg_type == "pill":
        draw.rounded_rectangle([36, 58, size - 36, size - 58], radius=80, fill=bg_color)
    elif bg_type == "parallelogram":
        points = [(40, 28), (size - 40, 40), (size - 40, size - 40), (40, size - 28)]
        draw.polygon(points, fill=bg_color)
    elif bg_type == "cut_corner":
        points = [(28, 28), (size - 28, 28), (size - 28, size - 28), (28, size - 28)]
        draw.polygon(points, fill=bg_color)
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

    frame_border = border_color if border_color else get_frame_border_color(bg_color)
    draw_frame_border(draw, size, frame_border)


def generate_icon_variant(name, bg_type, bg_color, fg_color, border_color=None):
    """Generates a high-res master image and saves both .png and multi-size .ico."""
    size = 256
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    draw_background(draw, size, bg_type, bg_color, border_color)

    stroke_w = int(size * 0.13)
    top = int(size * 0.23)
    bottom = int(size * 0.80)
    n_left = int(size * 0.15)
    center_pillar = int(size * 0.41)
    f_right = int(size * 0.82)

    draw_joined_nf(draw, size, stroke_w, top, bottom, n_left, center_pillar, f_right, fg_color)

    os.makedirs("output_icons6", exist_ok=True)
    png_path = f"output_icons6/{name}.png"
    ico_path = f"output_icons6/{name}.ico"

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

        ["nf_aurora_squircle", "squircle", (16, 88, 120, 255), (240, 250, 255, 255), (95, 180, 255, 255)],
        ["nf_midnight_octagon", "octagon", (20, 29, 63, 255), (255, 194, 87, 255), (255, 194, 87, 255)],
        ["nf_violet_pill", "pill", (95, 39, 168, 255), (248, 240, 255, 255), (248, 240, 255, 255)],
        ["nf_sunset_parallelogram", "parallelogram", (226, 103, 41, 255), (17, 17, 17, 255), (255, 242, 214, 255)],
        ["nf_cobalt_cut", "cut_corner", (24, 78, 186, 255), (231, 240, 255, 255), (255, 255, 255, 255)],
        ["nf_lime_circle_outline", "circle", (17, 22, 31, 255), (154, 235, 0, 255), (154, 235, 0, 255)],
        ["nf_ice_glow_rounded", "rounded", (240, 247, 255, 255), (54, 101, 220, 255), (54, 101, 220, 255)],
        ["nf_fuchsia_hex", "hexagon", (176, 34, 122, 255), (255, 238, 252, 255), (255, 238, 252, 255)],
        ["nf_turquoise_diamond", "diamond", (12, 127, 140, 255), (255, 245, 216, 255), (255, 245, 216, 255)],
        ["nf_amber_triangle", "triangle", (180, 95, 14, 255), (255, 250, 239, 255), (255, 250, 239, 255)],
    ]

    print("Generating icon matrix...")
    for config in styles:
        border = config[4] if len(config) > 4 else None
        generate_icon_variant(config[0], config[1], config[2], config[3], border)

    print("\nGeneration complete! Check the 'output_icons' directory for your assets.")