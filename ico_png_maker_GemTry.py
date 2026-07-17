import math
import os
from PIL import Image, ImageDraw, ImageFont


def draw_fused_text(draw, size, text, fill_color):
    """
    Renders 2 or 3 letters dynamically, using negative spacing to 
    force them to overlap and fuse together naturally like the original geometry.
    """
    # 1. Determine safe font sizes based on character count
    font_size = int(size * 0.45) if len(text) == 2 else int(size * 0.38)
    
    # Attempt to load a heavy system font for good geometric fusion
    try:
        # 'arialbd.ttf' (Arial Bold) is widely available on Windows
        font = ImageFont.truetype("arialbd.ttf", font_size)
    except IOError:
        # Fallback to default if needed, though default won't blend as heavily
        font = ImageFont.load_default()

    # 2. Calculate the total width with negative tracking (kerning) included
    # Negative spacing causes characters to mash together and fuse.
    kerning_offset = -int(font_size * 0.15) 
    
    total_width = 0
    char_widths = []
    
    for char in text:
        # Use getmask().getbbox() for modern, accurate pixel bounds
        bbox = font.getmask(char).getbbox()
        w = bbox[2] - bbox[0] if bbox else int(font_size * 0.5)
        char_widths.append(w)
        total_width += w + kerning_offset

    # Remove the extra dangling offset from the last character loop
    total_width -= kerning_offset

    # 3. Figure out global start positions to center the fused block
    current_x = (size - total_width) // 2
    
    # Get standard vertical alignment metrics
    sample_bbox = font.getmask("M").getbbox()
    char_height = sample_bbox[3] - sample_bbox[1] if sample_bbox else font_size
    start_y = (size - char_height) // 2 - int(char_height * 0.05) # Subtle optical nudge up

    # 4. Draw characters with negative tracking to blend them
    for i, char in enumerate(text):
        # We render onto a scratch canvas per-character to handle clean overlaps 
        # if opacity or complex blending is ever added, or just draw directly:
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
        return # Skip background drawing entirely
        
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


def generate_text_icon(text, style_suffix, bg_type, bg_color, fg_color, border_color=None):
    """Generates a high-res master image with dynamic text and saves PNG and multi-size ICO."""
    size = 256
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    # Convert text to uppercase safely for consistency
    text_clean = str(text).strip().upper()[:3]

    draw_background(draw, size, bg_type, bg_color, border_color)
    draw_fused_text(draw, size, text_clean, fg_color)

    output_dir = "output_icons_dynamic"
    os.makedirs(output_dir, exist_ok=True)
    
    # Filename schema handles character set and style type
    filename = f"{text_clean.lower()}_{style_suffix}"
    png_path = f"{output_dir}/{filename}.png"
    ico_path = f"{output_dir}/{filename}.ico"

    image.save(png_path, format="PNG")

    icon_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    image.save(ico_path, format="ICO", sizes=icon_sizes, bitmap_format="bmp")


if __name__ == "__main__":
    DARK_BG = (30, 30, 30, 255)
    LIGHT_BG = (240, 240, 240, 255)
    NOTIF_RED = (225, 45, 45, 255)
    WHITE = (255, 255, 255, 255)
    CLEAR = (0, 0, 0, 0)

    # Styles lookup matching your exact layout styles
    style_templates = [
        ["dark_standard", "rounded", DARK_BG, WHITE],
        ["dark_notif", "rounded", NOTIF_RED, WHITE],
        ["light_standard", "rounded", LIGHT_BG, DARK_BG],
        ["flat_dark", "transparent", CLEAR, DARK_BG],
        ["flat_white", "transparent", CLEAR, WHITE],
        ["border_notif", "bordered", DARK_BG, NOTIF_RED, NOTIF_RED],
        ["purple_hexagon", "hexagon", (128, 90, 213, 255), (232, 240, 255, 255)],
        ["aurora_squircle", "squircle", (16, 88, 120, 255), (240, 250, 255, 255), (95, 180, 255, 255)],
    ]

    # Apps mapping: Define what initials want what look
    apps_to_generate = [
        {"text": "NF", "styles": ["dark_standard", "dark_notif", "flat_white"]},
        {"text": "SYS", "styles": ["purple_hexagon", "flat_dark"]},
        {"text": "DB", "styles": ["aurora_squircle", "border_notif"]},
        {"text": "API", "styles": ["light_standard", "flat_white"]}
    ]

    print("Generating dynamic text icon matrices...")
    for app in apps_to_generate:
        text_glyph = app["text"]
        for template in style_templates:
            # Only generate specified styles to keep directories clean
            if template[0] in app["styles"]:
                border = template[4] if len(template) > 4 else None
                generate_text_icon(
                    text=text_glyph,
                    style_suffix=template[0],
                    bg_type=template[1],
                    bg_color=template[2],
                    fg_color=template[3],
                    border_color=border
                )

    print("\nGeneration complete! Check 'output_icons_dynamic' directory.")