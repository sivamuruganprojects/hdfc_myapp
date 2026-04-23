"""
Change all image paths from absolute to relative
This will work with both direct access and Apache proxy
"""
import re

# Read file
with open('static/login2.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Count before
absolute_count = len(re.findall(r'http://127\.0\.0\.1:8000/static/images/', content))
print(f"Found {absolute_count} absolute image paths")

# Replace absolute paths with relative paths
# http://127.0.0.1:8000/static/images/filename.ext -> /static/images/filename.ext
content = content.replace('http://127.0.0.1:8000/static/images/', '/static/images/')

# Also fix CSS url() references
content = re.sub(
    r'url\("http://127\.0\.0\.1:8000/static/images/',
    'url("/static/images/',
    content
)

# Count after
relative_count = len(re.findall(r'"/static/images/', content))
remaining_absolute = len(re.findall(r'http://127\.0\.0\.1:8000/static/images/', content))

print(f"\n✓ Conversion complete:")
print(f"  - Relative paths: {relative_count}")
print(f"  - Remaining absolute: {remaining_absolute}")

# Write back
with open('static/login2.html', 'w', encoding='utf-8') as f:
    f.write(content)

print(f"\n✓ All image paths are now relative: /static/images/")
print("This will work with both direct access and Apache proxy!")
