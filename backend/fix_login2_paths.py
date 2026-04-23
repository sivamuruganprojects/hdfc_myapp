"""Fix all relative paths in login2.html to use absolute URLs"""
import re

# Read the file
with open('static/login2.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace patterns - use actual HDFC Bank URLs
replacements = [
    # CSS url() with ../assets/ - use www.hdfc.bank.in (the real CDN)
    (r'url\(\.\./assets/', 'url(https://www.hdfc.bank.in/auth/resources/ctzsm/login/hdfc-retail-web/assets/'),
    (r'url\("\.\./assets/', 'url("https://www.hdfc.bank.in/auth/resources/ctzsm/login/hdfc-retail-web/assets/'),
    (r"url\('\.\./assets/", "url('https://www.hdfc.bank.in/auth/resources/ctzsm/login/hdfc-retail-web/assets/"),
    
    # CSS url() with ../../../img/
    (r'url\(\.\./\.\./\.\./img/', 'url(https://www.hdfc.bank.in/auth/resources/ctzsm/login/hdfc-retail-web/img/'),
    
    # Script src with /auth/ - use www.hdfc.bank.in
    (r'src="/auth/', 'src="https://www.hdfc.bank.in/auth/'),
    
    # CSS url() with ../fonts/
    (r'url\("\.\./fonts/', 'url("https://www.hdfc.bank.in/auth/resources/ctzsm/login/hdfc-retail-web/fonts/'),
    
    # Also fix any now.hdfc.bank.in/auth/resources to www.hdfc.bank.in/auth
    (r'https://now\.hdfc\.bank\.in/auth/resources', 'https://www.hdfc.bank.in/auth/resources'),
]

# Apply replacements
for pattern, replacement in replacements:
    content = re.sub(pattern, replacement, content)

# Write back
with open('static/login2.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ Fixed all relative paths in login2.html")
print("All CSS and image paths now use absolute URLs with https://www.hdfc.bank.in")
