import sys

with open('app/presentation/api/v1/auth.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix the exception handling
content = content.replace('except IntegrityError:', 'except IntegrityError as e:')
content = content.replace(
    'detail="Email already registered",\n        )',
    'detail="Email already registered",\n        ) from e'
)

with open('app/presentation/api/v1/auth.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('Fixed exception handling')
