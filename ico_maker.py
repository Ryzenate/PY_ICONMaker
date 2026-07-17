from PIL import Image, ImageDraw, ImageFont

def create_joined_nf_icon(output_path="nf_icon.ico"):
    # 1. Start with a high-res canvas for crisp rendering (256x256 is max standard ICO size)
    size = 256
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    
    # 2. Draw a smooth rounded background tile
    # Dark charcoal background to make the white lettering pop
    bg_color = (30, 30, 30, 255) 
    radius = 40
    draw.rounded_rectangle([10, 10, size - 10, size - 10], radius=radius, fill=bg_color)
    
    # 3. Geometry for the joined "NF" glyph
    # We construct this manually using polygons/rectangles to ensure perfect alignment
    # and a clean, single-letter fused look.
    
    stroke_w = 24       # Thickness of the letter lines
    top = 64            # Top boundary of letters
    bottom = 192        # Bottom boundary of letters
    
    # X-Coordinates for the pillars
    n_left = 60
    center_pillar = 120 # Fused right-N and left-F stem
    f_right = 180
    
    # --- Draw 'N' Left Pillar ---
    draw.rectangle([n_left, top, n_left + stroke_w, bottom], fill="white")
    
    # --- Draw Shared Center Pillar ---
    draw.rectangle([center_pillar, top, center_pillar + stroke_w, bottom], fill="white")
    
    # --- Draw 'N' Diagonal Bridge ---
    # Connects top-left pillar to bottom-center pillar
    diagonal_points = [
        (n_left + stroke_w, top),
        (center_pillar, bottom - stroke_w // 2),
        (center_pillar, bottom),
        (n_left + stroke_w, top + stroke_w // 2)
    ]
    draw.polygon(diagonal_points, fill="white")
    
    # --- Draw 'F' Horizontal Arms ---
    # Top arm
    draw.rectangle([center_pillar + stroke_w, top, f_right, top + stroke_w], fill="white")
    # Middle arm
    draw.rectangle([center_pillar + stroke_w, top + 44, f_right - 15, top + 44 + stroke_w], fill="white")

    # 4. Save as a multi-resolution .ico file
    # Windows uses different sizes depending on the display view (Desktop, Explorer list, etc.)
    icon_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    image.save(output_path, format="ICO", sizes=icon_sizes, bitmap_format="bmp")
    print(f"Success: Icon saved to {output_path}")

if __name__ == "__main__":
    create_joined_nf_icon()