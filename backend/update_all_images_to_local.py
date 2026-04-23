"""
Update ALL image paths in login2.html to use local backend server
For images we don't have locally, keep external URLs
"""
import re

# Read file
with open('static/login2.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Count images before
img_count = len(re.findall(r'<img[^>]+src=', content))
print(f"Found {img_count} img tags to process")

# Map of images we have locally (filename in HTML -> filename in our static/images/)
local_images = {
    'hdfc-logo.svg': 'Logo.svg',
    'hdfc-logo-two.png': 'hdfc_logo_png.png',
    'hdfclogo.gif': 'hdfclogo.gif',
}

# Function to replace img src
def replace_img_src(match):
    """Replace image src with local path if available, otherwise use external URL"""
    before_src = match.group(1)  # Everything before src=
    quote = match.group(2)  # " or '
    path = match.group(3)  # The actual path
    after_src = match.group(4)  # Everything after closing quote
    
    # Get filename from path
    filename = path.split('/')[-1].split('?')[0]  # Remove query params if any
    
    # Check if we have this image locally
    if filename in local_images:
        new_path = f'http://127.0.0.1:8000/static/images/{local_images[filename]}'
        print(f"  ✓ Local: {filename} -> {local_images[filename]}")
    else:
        # Use external URL
        if path.startswith('http'):
            new_path = path  # Already full URL
        else:
            new_path = f'https://www.hdfc.bank.in{path}'
        # Don't print every external image to keep output clean
    
    return f'<img{before_src}src={quote}{new_path}{quote}{after_src}'

# Pattern to match img tags with src attribute
# Handles: <img ... src="..." ...> and <img ... src='...' ...>
pattern = r'<img([^>]*?)src=(["\'])([^"\']+)\2([^>]*?)>'

# Apply replacement
content = re.sub(pattern, replace_img_src, content)

# Also fix CSS url() references for logos
css_logo_pattern = r'background:\s*url\(["\']?(/auth/resources/[^)"\'\s]+hdfc-logo[^)"\'\s]*)["\']?\)'
def replace_css_logo(match):
    path = match.group(1)
    filename = path.split('/')[-1]
    if filename in local_images:
        return f'background: url("http://127.0.0.1:8000/static/images/{local_images[filename]}")'
    return match.group(0)

content = re.sub(css_logo_pattern, replace_css_logo, content)

# Write back
with open('static/login2.html', 'w', encoding='utf-8') as f:
    f.write(content)

print(f"\n✓ Updated all image paths in login2.html")
print(f"  - Local images use: http://127.0.0.1:8000/static/images/")
print(f"  - External images use: https://www.hdfc.bank.in/auth/resources/...")
