"""
Create missing image files
"""
import os
from PIL import Image, ImageDraw, ImageFont

images_dir = 'static/images'

# SVG template
svg_template = '''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <rect width="100%" height="100%" fill="#f0f0f0"/>
  <text x="50%" y="50%" font-family="Arial" font-size="14" fill="#666" text-anchor="middle" dominant-baseline="middle">{name}</text>
</svg>'''

# Create SVG files
svg_files = {
    'login.svg': (800, 600, 'Login Background'),
    'appstore.svg': (120, 40, 'App Store'),
    'googleplay.svg': (135, 40, 'Google Play'),
}

for filename, (width, height, label) in svg_files.items():
    filepath = os.path.join(images_dir, filename)
    if not os.path.exists(filepath):
        svg_content = svg_template.format(width=width, height=height, name=label)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(svg_content)
        print(f"✓ Created: {filename} ({width}x{height})")
    else:
        print(f"⊘ Skip: {filename} (exists)")

# Create PNG/GIF files
raster_files = {
    'hdfc-logo-two.png': (191, 41),
    'DigiCert_final-2.gif': (398, 151),
}

for filename, (width, height) in raster_files.items():
    filepath = os.path.join(images_dir, filename)
    if not os.path.exists(filepath):
        img = Image.new('RGB', (width, height), color='#f0f0f0')
        draw = ImageDraw.Draw(img)
        
        text = filename.replace('.png', '').replace('.gif', '')
        try:
            font = ImageFont.truetype("arial.ttf", 12)
        except:
            font = ImageFont.load_default()
        
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        x = (width - text_width) // 2
        y = (height - text_height) // 2
        
        draw.text((x, y), text, fill='#666666', font=font)
        img.save(filepath)
        print(f"✓ Created: {filename} ({width}x{height})")
    else:
        print(f"⊘ Skip: {filename} (exists)")

print("\n✓ All missing images created!")
