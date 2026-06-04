from RequestIA import validate_email

# Cas nominaux
assert validate_email("user@example.com") == True
assert validate_email("test.user+tag@domain.co.uk") == True

# Cas invalides
assert validate_email("invalid.email") == False
assert validate_email("@example.com") == False
assert validate_email("user@") == False
assert validate_email("") == False
assert validate_email(None) == False

print("Tous les tests passent !")
