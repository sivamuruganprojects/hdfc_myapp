"""
Fix all corrupted img tags in login2.html
"""
import re

# Read file
with open('static/login2.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Count corrupted tags before
corrupted_count = len(re.findall(r'<imghttps://www\.hdfc\.bank\.in', content))
print(f"Found {corrupted_count} corrupted img tags")

# Fix pattern: <imghttps://www.hdfc.bank.in ... src="/auth/resources/..." ...>
# Replace with: <img ... src="https://www.hdfc.bank.in/auth/resources/..." ...>
def fix_corrupted_img(match):
    """Fix corrupted img tag"""
    attributes = match.group(1)  # Everything between <imghttps://www.hdfc.bank.in and >
    
    # Extract src attribute
    src_match = re.search(r'src="(/auth/resources/[^"]+)"', attributes)
    if src_match:
        old_src = src_match.group(1)
        new_src = f'https://www.hdfc.bank.in{old_src}'
        attributes = attributes.replace(f'src="{old_src}"', f'src="{new_src}"')
    
    return f'<img {attributes}>'

# Apply fix
content = re.sub(
    r'<imghttps://www\.hdfc\.bank\.in\s+([^>]+)>',
    fix_corrupted_img,
    content
)

# Verify fix
corrupted_after = len(re.findall(r'<imghttps://www\.hdfc\.bank\.in', content))
print(f"Remaining corrupted tags: {corrupted_after}")

# Write back
with open('static/login2.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("✓ Fixed all corrupted img tags")
print("  - All images now use proper <img> tags")
print("  - External images point to https://www.hdfc.bank.in/auth/resources/...")
