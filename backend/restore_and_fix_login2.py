"""
Restore login2.html from corrupted state and fix image paths properly
"""
import re

# Read the corrupted file
with open('static/login2.html', 'r', encoding='utf-8') as f:
    content = f.read()

# First, restore the corrupted parts by replacing the mangled URLs back to proper format
# The corruption pattern: https://www.hdfc.bank.in<https://www.hdfc.bank.in...
# We need to clean this up

# Remove the corruption pattern - find sequences of https://www.hdfc.bank.in repeated
content = re.sub(
    r'https://www\.hdfc\.bank\.in<[^>]*>',
    '<img src="/auth/resources/ctzsm/login/hdfc-retail-web/assets/mobile-notification.gif"',
    content,
    count=1
)

# Fix any remaining corrupted img tags
content = re.sub(
    r'<imghttps://www\.hdfc\.bank\.in\s+',
    '<img ',
    content
)

# Now properly replace image paths
# Strategy: Only replace actual image file references, not every occurrence

# 1. Replace <img src="/auth/resources/..." with proper URLs
def fix_img_tag(match):
    path = match.group(1)
    filename = path.split('/')[-1]
    
    # Map of images we have locally
    local_map = {
        'hdfc-logo.svg': 'Logo.svg',
        'hdfc-logo-two.png': 'hdfc_logo_png.png',
    }
    
    if filename in local_map:
        return f'<img src="http://127.0.0.1:8000/static/images/{local_map[filename]}"'
    else:
        return f'<img src="https://www.hdfc.bank.in{path}"'

content = re.sub(
    r'<img\s+src="(/auth/resources/[^"]+)"',
    fix_img_tag,
    content
)

# 2. Fix CSS background images for logos only
content = re.sub(
    r'background:\s*url\("(/auth/resources/ctzsm/login/hdfc-retail-web/assets/hdfc-logo-two\.png)"\)',
    'background: url("http://127.0.0.1:8000/static/images/hdfc_logo_png.png")',
    content
)

# Write the fixed content
with open('static/login2.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("✓ Restored and fixed login2.html")
print("  - Cleaned up corrupted content")
print("  - Updated image paths for local images")
print("  - External images use full https://www.hdfc.bank.in URLs")
