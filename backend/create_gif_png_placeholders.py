"""
Create simple PNG placeholders for missing GIF and PNG files
"""
from PIL import Image, ImageDraw, ImageFont
import os

# Missing non-SVG images
missing_images = {
    'digicert_icon.png': (136, 50),
    'mobile-notification.gif': (160, 160),
    'new-badge-passwordless.gif': (50, 20),
}

images_dir = 'static/images'
created = 0

for filename, (width, height) in missing_images.items():
    filepath = os.path.join(images_dir, filename)
    
    # Skip if exists
    if os.path.exists(filepath):
        print(f"  ⊘ Skip: {filename} (already exists)")
        continue
    
    # Create image
    img = Image.new('RGB', (width, height), color='#f0f0f0')
    draw = ImageDraw.Draw(img)
    
    # Add text
    text = filename.replace('.gif', '').replace('.png', '')
    try:
        # Try to use a font
        font = ImageFont.truetype("arial.ttf", 10)
    except:
        # Fallback to default font
        font = ImageFont.load_default()
    
    # Calculate text position (center)
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (width - text_width) // 2
    y = (height - text_height) // 2
    
    draw.text((x, y), text, fill='#999999', font=font)
    
    # Save
    img.save(filepath)
    print(f"  ✓ Created: {filename} ({width}x{height})")
    created += 1

print(f"\n✓ Created {created} placeholder images")
