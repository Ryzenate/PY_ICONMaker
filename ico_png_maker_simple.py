import os
from PIL import Image, ImageDraw

def draw_joined_nf(draw, size, stroke_w, top, bottom, n_left, center_pillar, f_right, fill_color):
    """Manually draws the perfectly fused NF glyph geometry."""
    # 1. Left Pillar (N)
    draw.rectangle([n_left, top, n_left + stroke_w, bottom], fill=fill_color)
    
    # 2. Shared Center Pillar (Right of N / Spine of F)
    draw.rectangle([center_pillar, top, center_pillar + stroke_w, bottom], fill=fill_color)
    
    # 3. Diagonal Bridge (N)
    diagonal_points = [
        (n_left + stroke_w, top),
        (center_pillar, bottom - stroke_w // 2),
        (center_pillar, bottom),
        (n_left + stroke_w, top + stroke_w // 2)
    ]
    draw.polygon(diagonal_points, fill=fill_color)
    
    # 4. Horizontal Arms (F)
    # Top arm
    draw.rectangle([center_pillar + stroke_w, top, f_right, top + stroke_w], fill=fill_color)
    # Middle arm
    mid_y = top + int((bottom - top) * 0.35)
    draw.rectangle([center_pillar + stroke_w, mid_y, f_right - 15, mid_y + stroke_w], fill=fill_color)

def generate_icon_variant(name, bg_type, bg_color, fg_color, border_color=None):
    """Generates a high-res master image and saves both .png and multi-size .ico."""
    size = 256
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    
    # Draw Background Style
    if bg_type == "rounded":
        radius = 40
        draw.rounded_rectangle([10, 10, size - 10, size - 10], radius=radius, fill=bg_color)
    elif bg_type == "circle":
        draw.ellipse([10, 10, size - 10, size - 10], fill=bg_color)
    elif bg_type == "bordered":
        radius = 40
        # Draw outer thin border line, leave center transparent or filled
        draw.rounded_rectangle([10, 10, size - 10, size - 10], radius=radius, fill=bg_color, outline=border_color, width=6)
    # If bg_type is "transparent", we do nothing here and leave it clear
    
    # Glyph Dimensions
    stroke_w = 24
    top = 64
    bottom = 192
    n_left = 60
    center_pillar = 120
    f_right = 180
    
    # Draw the NF symbol
    draw_joined_nf(draw, size, stroke_w, top, bottom, n_left, center_pillar, f_right, fg_color)
    
    # Save Layouts
    os.makedirs("output_icons7", exist_ok=True)
    png_path = f"output_icons7/{name}.png"
    ico_path = f"output_icons7/{name}.ico"
    
    # Save PNG
    image.save(png_path, format="PNG")
    
    # Save Multi-Res Windows ICO
    icon_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    image.save(ico_path, format="ICO", sizes=icon_sizes, bitmap_format="bmp")

if __name__ == "__main__":
    # --- Color Palette Declarations ---
    DARK_BG   = (30, 30, 30, 255)
    LIGHT_BG  = (240, 240, 240, 255)
    NOTIF_RED = (225, 45, 45, 255)
    WHITE     = (255, 255, 255, 255)
    CLEAR     = (0, 0, 0, 0)
    
    # Define the design matrix [File_Name, Style, BG_Color, FG_Color, Optional_Border]
    styles = [
        # 1. Dark Theme (Modern App Style)
        ["nf_dark_standard", "rounded", DARK_BG, WHITE],
        ["nf_dark_reversed", "rounded", WHITE, DARK_BG],
        ["nf_dark_notif",    "rounded", NOTIF_RED, WHITE],
        
        # 2. Light Theme (Clean Minimalist Style)
        ["nf_light_standard", "rounded", LIGHT_BG, DARK_BG],
        ["nf_light_reversed", "rounded", DARK_BG, LIGHT_BG],
        ["nf_light_notif",    "rounded", NOTIF_RED, LIGHT_BG],
        
        # 3. Transparent / Bare Glyph (Perfect for clean taskbars or custom UI docks)
        ["nf_flat_dark",     "transparent", CLEAR, DARK_BG],
        ["nf_flat_white",    "transparent", CLEAR, WHITE],
        ["nf_flat_notif",    "transparent", CLEAR, NOTIF_RED],
        
        # 4. Circular & Bordered (Token / Avatar style)
        ["nf_circle_dark",   "circle", DARK_BG, WHITE],
        ["nf_border_notif",  "bordered", DARK_BG, NOTIF_RED, NOTIF_RED] 
    ]
    
    print("Generating icon matrix...")
    for config in styles:
        border = config[4] if len(config) > 4 else None
        generate_icon_variant(config[0], config[1], config[2], config[3], border)
        
    print("\nGeneration complete! Check the 'output_icons' directory for your assets.")