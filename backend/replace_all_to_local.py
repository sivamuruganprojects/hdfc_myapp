"""
Replace ALL image paths to use local backend server
Simply replace the base URL, keeping the filename
"""
import re

# Read file
with open('static/login2.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Count before
external_count = len(re.findall(r'https://www\.hdfc\.bank\.in/auth/resources/', content))
print(f"Found {external_count} external resource references")

# Replace all https://www.hdfc.bank.in/auth/resources/.../*.ext with http://127.0.0.1:8000/static/images/*.ext
# This keeps just the filename and changes the base path

def replace_path(match):
    """Extract filename and replace with local path"""
    full_path = match.group(1)
    # Get just the filename (last part after /)
    filename = full_path.split('/')[-1]
    # Remove any query parameters
    filename = filename.split('?')[0]
    return f'src="http://127.0.0.1:8000/static/images/{filename}"'

# Replace in img src attributes
content = re.sub(
    r'src="https://www\.hdfc\.bank\.in/auth/resources/[^"]+/([^"/]+)"',
    replace_path,
    content
)

# Also replace in CSS url() references
def replace_css_url(match):
    """Extract filename and replace with local path in CSS"""
    full_path = match.group(1)
    filename = full_path.split('/')[-1].split('?')[0]
    return f'url("http://127.0.0.1:8000/static/images/{filename}")'

content = re.sub(
    r'url\(["\']?https://www\.hdfc\.bank\.in/auth/resources/[^)]+/([^"/\)]+)["\']?\)',
    replace_css_url,
    content
)

# Count after
local_count = len(re.findall(r'http://127\.0\.0\.1:8000/static/images/', content))
remaining_external = len(re.findall(r'https://www\.hdfc\.bank\.in/auth/resources/', content))

print(f"\n✓ Replaced paths:")
print(f"  - Local paths: {local_count}")
print(f"  - Remaining external: {remaining_external}")

# Write back
with open('static/login2.html', 'w', encoding='utf-8') as f:
    f.write(content)

print(f"\n✓ All image paths updated to: http://127.0.0.1:8000/static/images/")
