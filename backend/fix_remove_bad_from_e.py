# Read the file
with open('app/presentation/api/v1/auth.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Remove the first incorrect "from e" (the one NOT in the except clause)
# This is in the "if existing_user" section
content = content.replace(
    'if existing_user:\n        raise HTTPException(\n            status_code=status.HTTP_400_BAD_REQUEST,\n            detail="Email already registered",\n        ) from e',
    'if existing_user:\n        raise HTTPException(\n            status_code=status.HTTP_400_BAD_REQUEST,\n            detail="Email already registered",\n        )'
)

# Write the file
with open('app/presentation/api/v1/auth.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('Fixed auth.py - removed incorrect from e')
