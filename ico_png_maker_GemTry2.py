import math
import os
from PIL import Image, ImageDraw, ImageFont


def draw_fused_text(draw, size, text, fill_color):
    """
    Renders 2 or 3 letters dynamically, using negative spacing to 
    force them to overlap and fuse together naturally like the original geometry.
    """
    # Determine safe font sizes based on character count
    font_size = int(size * 0.45) if len(text) == 2 else int(size * 0.38)
    
    # Attempt to load a heavy system font for good geometric fusion
    try:
        # 'arialbd.ttf' (Arial Bold) is widely available on Windows
        font = ImageFont.truetype("arialbd.ttf", font_size)
    except IOError:
        font = ImageFont.load_default()

    # Calculate the total width with negative tracking (kerning) included
    kerning_offset = -int(font_size * 0.15) 
    
    total_width = 0
    char_widths = []
    
    for char in text:
        bbox = font.getmask(char).getbbox()
        w = bbox[2] - bbox[0] if bbox else int(font_size * 0.5)
        char_widths.append(w)
        total_width += w + kerning_offset

    # Remove the extra dangling offset from the last character loop
    total_width -= kerning_offset

    # Figure out global start positions to center the fused block
    current_x = (size - total_width) // 2
    
    # Get standard vertical alignment metrics
    sample_bbox = font.getmask("M").getbbox()
    char_height = sample_bbox[3] - sample_bbox[1] if sample_bbox else font_size
    start_y = (size - char_height) // 2 - int(char_height * 0.05) # Subtle optical nudge up

    # Draw characters with negative tracking to blend them
    for i, char in enumerate(text):
        draw.text((current_x, start_y), char, font=font, fill=fill_color)
        current_x += char_widths[i] + kerning_offset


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
    if bg_type == "transparent":
        return
        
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
            (size // 2, 18), (size - 46, 46), (size - 18, size // 2), (size - 46, size - 46),
            (size // 2, size - 18), (46, size - 46), (18, size // 2), (46, 46)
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
            (size // 2, 18), (size - 36, size // 4), (size - 36, size * 3 // 4),
            (size // 2, size - 18), (36, size * 3 // 4), (36, size // 4)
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


def generate_icon_variant(text, style_name, bg_type, bg_color, fg_color, border_color=None):
    """Generates a high-res master image and saves both .png and multi-size .ico."""
    size = 256
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    # Sanitize text
    text_clean = str(text).strip().upper()[:3]

    draw_background(draw, size, bg_type, bg_color, border_color)
    draw_fused_text(draw, size, text_clean, fg_color)

    # Output directory matching original schema style
    output_dir = "output_icons_dynamic"
    os.makedirs(output_dir, exist_ok=True)
    
    # Replaces the hardcoded prefix with the dynamic text string
    filename = f"{text_clean.lower()}_{style_name}"
    png_path = f"{output_dir}/{filename}.png"
    ico_path = f"{output_dir}/{filename}.ico"

    image.save(png_path, format="PNG")

    icon_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    image.save(ico_path, format="ICO", sizes=icon_sizes, bitmap_format="bmp")


if __name__ == "__main__":
    # =========================================================================
    # CONFIGURATION VARIABLE: Change this text to instantly update all variants
    # =========================================================================
    TARGET_TEXT = "FOO"  # Supports 2 or 3 letters (e.g., "NF", "DB", "API", etc.)
    # =========================================================================

    DARK_BG = (30, 30, 30, 255)
    LIGHT_BG = (240, 240, 240, 255)
    NOTIF_RED = (225, 45, 45, 255)
    WHITE = (255, 255, 255, 255)
    CLEAR = (0, 0, 0, 0)

    # Restored your entire structural matrix mapping with generic semantic style naming
    styles = [
        ["dark_standard", "rounded", DARK_BG, WHITE],
        ["dark_reversed", "rounded", WHITE, DARK_BG],
        ["dark_notif", "rounded", NOTIF_RED, WHITE],

        ["light_standard", "rounded", LIGHT_BG, DARK_BG],
        ["light_reversed", "rounded", DARK_BG, LIGHT_BG],
        ["light_notif", "rounded", NOTIF_RED, LIGHT_BG],

        ["flat_dark", "transparent", CLEAR, DARK_BG],
        ["flat_white", "transparent", CLEAR, WHITE],
        ["flat_notif", "transparent", CLEAR, NOTIF_RED],

        ["circle_dark", "circle", DARK_BG, WHITE],
        ["border_notif", "bordered", DARK_BG, NOTIF_RED, NOTIF_RED],

        ["teal_triangle", "triangle", (8, 145, 145, 255), (252, 252, 252, 255)],
        ["orange_diamond", "diamond", (255, 127, 80, 255), (18, 31, 52, 255)],
        ["purple_hexagon", "hexagon", (128, 90, 213, 255), (232, 240, 255, 255)],
        ["cyan_circle", "circle", (0, 180, 216, 255), (7, 33, 60, 255)],
        ["lime_rounded", "rounded", (136, 216, 0, 255), (40, 50, 65, 255)],
        ["blue_border", "bordered", (30, 60, 160, 255), (255, 200, 70, 255), (255, 200, 70, 255)],
        ["magenta_star", "star", (202, 57, 146, 255), (255, 245, 210, 255)],
        ["gold_triangle", "triangle", (212, 175, 55, 255), (48, 35, 22, 255)],
        ["mint_diamond", "diamond", (92, 198, 149, 255), (26, 47, 70, 255)],
        ["navy_hexagon", "hexagon", (18, 41, 75, 255), (255, 154, 87, 255)],

        ["aurora_squircle", "squircle", (16, 88, 120, 255), (240, 250, 255, 255), (95, 180, 255, 255)],
        ["midnight_octagon", "octagon", (20, 29, 63, 255), (255, 194, 87, 255), (255, 194, 87, 255)],
        ["violet_pill", "pill", (95, 39, 168, 255), (248, 240, 255, 255), (248, 240, 255, 255)],
        ["sunset_parallelogram", "parallelogram", (226, 103, 41, 255), (17, 17, 17, 255), (255, 242, 214, 255)],
        ["cobalt_cut", "cut_corner", (24, 78, 186, 255), (231, 240, 255, 255), (255, 255, 255, 255)],
        ["lime_circle_outline", "circle", (17, 22, 31, 255), (154, 235, 0, 255), (154, 235, 0, 255)],
        ["ice_glow_rounded", "rounded", (240, 247, 255, 255), (54, 101, 220, 255), (54, 101, 220, 255)],
        ["fuchsia_hex", "hexagon", (176, 34, 122, 255), (255, 238, 252, 255), (255, 238, 252, 255)],
        ["turquoise_diamond", "diamond", (12, 127, 140, 255), (255, 245, 216, 255), (255, 245, 216, 255)],
        ["amber_triangle", "triangle", (180, 95, 14, 255), (255, 250, 239, 255), (255, 250, 239, 255)],
    ]

    print(f"Generating icon matrix for text target: '{TARGET_TEXT.upper()}'...")
    for config in styles:
        border = config[4] if len(config) > 4 else None
        generate_icon_variant(TARGET_TEXT, config[0], config[1], config[2], config[3], border)

    print(f"\nGeneration complete! Check 'output_icons_dynamic' for your '{TARGET_TEXT.lower()}_*.ico' files.")