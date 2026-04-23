"""Fix login2.html to use paths that work with Apache proxy"""
import re

# Read the file
with open('static/login2.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace all www.hdfc.bank.in/auth/resources with relative /auth/resources
# This way Apache can proxy them correctly
content = re.sub(
    r'https://www\.hdfc\.bank\.in/auth/resources',
    '/auth/resources',
    content
)

# Also fix any now.hdfc.bank.in/auth/resources
content = re.sub(
    r'https://now\.hdfc\.bank\.in/auth/resources',
    '/auth/resources',
    content
)

# Write back
with open('static/login2.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ Fixed all paths in login2.html to use /auth/resources")
print("Apache will proxy these to www.hdfc.bank.in")
