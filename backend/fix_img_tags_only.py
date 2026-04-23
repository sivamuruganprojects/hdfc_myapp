"""
Fix only <img src="..."> tags in login2.html to use local backend paths
This script is very conservative and only touches img src attributes
"""
import re

# Read file
with open('static/login2.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Count before
img_count_before = len(re.findall(r'<img[^>]+src=', content))
print(f"Found {img_count_before} img tags before processing")

# Define replacement function for img src only
def replace_img_src_only(match):
    """Replace /auth/resources paths in img src with local or external full URL"""
    before_src = match.group(1)  # Everything before src=
    quote = match.group(2)  # " or '
    path = match.group(3)  # The actual path
    after_src = match.group(4)  # Everything after the closing quote
    
    # Get filename
    filename = path.split('/')[-1]
    
    # Map of images we might have locally (conservative list)
    local_images = {
        'hdfc-logo.svg': 'Logo.svg',
        'hdfc-logo-two.png': 'hdfc_logo_png.png',
    }
    
    # Decide on replacement
    if filename in local_images:
        new_path = f'http://127.0.0.1:8000/static/images/{local_images[filename]}'
    else:
        new_path = f'https://www.hdfc.bank.in{path}'
    
    return f'<img{before_src}src={quote}{new_path}{quote}{after_src}'

# Pattern: <img ... src="/auth/resources/..." ...>
# Very specific pattern to avoid false matches
pattern = r'<img([^>]*?)src=(["\'])(/auth/resources/[^"\']+)\2([^>]*?)>'

content = re.sub(pattern, replace_img_src_only, content)

# Count after
img_count_after = len(re.findall(r'<img[^>]+src=', content))
print(f"Found {img_count_after} img tags after processing")

# Write back
with open('static/login2.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("✓ Fixed img src attributes only")
print("  - Local images: http://127.0.0.1:8000/static/images/...")
print("  - External images: https://www.hdfc.bank.in/auth/resources/...")
