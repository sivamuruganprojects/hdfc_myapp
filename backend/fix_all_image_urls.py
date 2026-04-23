"""
Fix ALL image URLs in login2.html - comprehensive fix
Replace both www.hdfc.bank.in and now.hdfc.bank.in URLs
"""
import re

# Read file
with open('static/login2.html', 'r', encoding='utf-8') as f:
    content = f.read()

print("Fixing image URLs...")

# Count before
www_count = len(re.findall(r'src="https://www\.hdfc\.bank\.in', content))
now_count = len(re.findall(r'src="https://now\.hdfc\.bank\.in', content))
print(f"Found {www_count} images with www.hdfc.bank.in")
print(f"Found {now_count} images with now.hdfc.bank.in")

# Function to extract filename and create local path
def get_local_path(url):
    """Extract filename from URL and return local path"""
    # Get filename (last part after /)
    filename = url.split('/')[-1].split('?')[0]
    return f'http://127.0.0.1:8000/static/images/{filename}'

# Replace www.hdfc.bank.in image URLs
def replace_www_img(match):
    full_url = match.group(1)
    local_path = get_local_path(full_url)
    return f'src="{local_path}"'

content = re.sub(
    r'src="(https://www\.hdfc\.bank\.in/[^"]+\.(svg|png|gif|jpg|jpeg))"',
    replace_www_img,
    content,
    flags=re.IGNORECASE
)

# Replace now.hdfc.bank.in image URLs
def replace_now_img(match):
    full_url = match.group(1)
    local_path = get_local_path(full_url)
    return f'src="{local_path}"'

content = re.sub(
    r'src="(https://now\.hdfc\.bank\.in/[^"]+\.(svg|png|gif|jpg|jpeg))"',
    replace_now_img,
    content,
    flags=re.IGNORECASE
)

# Also fix any /auth/resources paths that might remain
content = re.sub(
    r'src="(/auth/resources/[^"]+\.(svg|png|gif|jpg|jpeg))"',
    lambda m: f'src="{get_local_path(m.group(1))}"',
    content,
    flags=re.IGNORECASE
)

# Count after
local_count = len(re.findall(r'src="http://127\.0\.0\.1:8000/static/images/', content))
remaining_www = len(re.findall(r'src="https://www\.hdfc\.bank\.in', content))
remaining_now = len(re.findall(r'src="https://now\.hdfc\.bank\.in', content))

print(f"\nAfter fix:")
print(f"  Local images: {local_count}")
print(f"  Remaining www.hdfc.bank.in: {remaining_www}")
print(f"  Remaining now.hdfc.bank.in: {remaining_now}")

# Write back
with open('static/login2.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("\n✓ All image URLs fixed!")
