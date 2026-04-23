"""
Fix image paths in login2.html to use local backend server
"""
import re

# Read the file
with open('static/login2.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Map of common images we have locally
local_images = {
    'hdfc-logo.svg': 'Logo.svg',
    'hdfc-logo-two.png': 'hdfc_logo_png.png',
    'hdfclogo.gif': 'hdfclogo.gif',
}

# Replace image src attributes in <img> tags
# Pattern: <img ... src="/auth/resources/.../filename" ...>
def replace_img_src(match):
    full_match = match.group(0)
    path = match.group(1)
    filename = path.split('/')[-1]
    
    # Check if we have this image locally
    if filename in local_images:
        local_file = local_images[filename]
        return full_match.replace(path, f'http://127.0.0.1:8000/static/images/{local_file}')
    else:
        # Use full external URL
        return full_match.replace(path, f'https://www.hdfc.bank.in{path}')

# Replace CSS url() references
# Pattern: url("/auth/resources/.../filename")
def replace_css_url(match):
    quote = match.group(1)  # Can be " or ' or empty
    path = match.group(2)
    filename = path.split('/')[-1]
    
    # Check if we have this image locally
    if filename in local_images:
        local_file = local_images[filename]
        return f'url({quote}http://127.0.0.1:8000/static/images/{local_file}{quote})'
    else:
        # Use full external URL
        return f'url({quote}https://www.hdfc.bank.in{path}{quote})'

# Apply replacements
# Replace <img src="...">
content = re.sub(
    r'<img([^>]*)\ssrc="(/auth/resources/[^"]+)"',
    replace_img_src,
    content
)

# Replace url("...") and url('...') and url(...)
content = re.sub(
    r'url\((["\']?)(/auth/resources/[^)"\'\s]+)\1\)',
    replace_css_url,
    content
)

# Write back
with open('static/login2.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("✓ Updated image paths in login2.html")
print("  - Local images point to: http://127.0.0.1:8000/static/images/")
print("  - External images point to: https://www.hdfc.bank.in/auth/resources/...")
