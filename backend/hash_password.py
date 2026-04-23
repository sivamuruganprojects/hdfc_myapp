"""Hash password for Bala"""
import bcrypt

password = "bala123"
hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
print(hashed.decode('utf-8'))
