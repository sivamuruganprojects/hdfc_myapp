"""
Revert all image URLs back to external HDFC URLs
This will restore the working state before we changed the paths
"""
import re

# Read file
with open('static/login2.html', 'r', encoding='utf-8') as f:
    content = f.read()

print("Reverting image URLs to external HDFC URLs...")

# Count before
local_count = len(re.findall(r'src="http://127\.0\.0\.1:8000/static/images/', content))
print(f"Found {local_count} local image references")

# Replace local paths back to external URLs
# Pattern: http://127.0.0.1:8000/static/images/filename.ext
# Replace with: /auth/resources/ctzsm/login/hdfc-retail-web/assets/filename.ext

def revert_to_external(match):
    """Convert local path back to external path"""
    filename = match.group(1)
    # Use relative path that Apache can proxy
    return f'src="/auth/resources/ctzsm/login/hdfc-retail-web/assets/{filename}"'

content = re.sub(
    r'src="http://127\.0\.0\.1:8000/static/images/([^"]+)"',
    revert_to_external,
    content
)

# Also fix CSS url() references
content = re.sub(
    r'url\("http://127\.0\.0\.1:8000/static/images/([^"]+)"\)',
    lambda m: f'url("/auth/resources/ctzsm/login/hdfc-retail-web/assets/{m.group(1)}")',
    content
)

# Count after
local_after = len(re.findall(r'src="http://127\.0\.0\.1:8000/static/images/', content))
external_after = len(re.findall(r'src="/auth/resources/', content))

print(f"\nAfter revert:")
print(f"  Local images: {local_after}")
print(f"  External images: {external_after}")

# Write back
with open('static/login2.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("\n✓ All image URLs reverted to external paths!")
print("Images will now load from HDFC CDN via Apache proxy")
