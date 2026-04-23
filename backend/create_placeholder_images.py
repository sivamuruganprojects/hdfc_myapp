"""
Create placeholder SVG images for missing files
"""
import os

# List of missing images needed by login2.html
missing_images = [
    'browser-setting-logo.svg',
    'chrome.svg',
    'coming_soon.svg',
    'cookie.svg',
    'digicert_icon.png',
    'digicert_placeholder.svg',
    'edge.svg',
    'failure_icon_updated.svg',
    'firefox.svg',
    'kavach-notification-stepper.svg',
    'login-qr-code.svg',
    'mobile-notification.gif',
    'new-badge-passwordless.gif',
    'new-icon-kavach.svg',
    'notification-bell-kavach.svg',
    'primary-device.svg',
    'refresh-icon.svg',
    'safari.svg',
    'warning_icon.svg',
]

# Simple SVG placeholder template
svg_template = '''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <rect width="100%" height="100%" fill="#f0f0f0"/>
  <text x="50%" y="50%" font-family="Arial" font-size="12" fill="#999" text-anchor="middle" dominant-baseline="middle">{name}</text>
</svg>'''

# Create placeholders
images_dir = 'static/images'
created = 0

for img in missing_images:
    filepath = os.path.join(images_dir, img)
    
    # Skip if already exists
    if os.path.exists(filepath):
        print(f"  ⊘ Skip: {img} (already exists)")
        continue
    
    # Only create SVG placeholders (skip GIF and PNG for now)
    if img.endswith('.svg'):
        # Determine size based on image name
        if 'logo' in img.lower():
            width, height = 200, 60
        elif 'icon' in img.lower():
            width, height = 40, 40
        elif 'browser' in img.lower() or 'chrome' in img or 'edge' in img or 'safari' in img or 'firefox' in img:
            width, height = 48, 48
        else:
            width, height = 100, 100
        
        svg_content = svg_template.format(width=width, height=height, name=img.replace('.svg', ''))
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(svg_content)
        
        print(f"  ✓ Created: {img} ({width}x{height})")
        created += 1
    else:
        print(f"  ⊘ Skip: {img} (not SVG)")

print(f"\n✓ Created {created} placeholder images")
print(f"Note: GIF and PNG files need to be downloaded or created separately")
