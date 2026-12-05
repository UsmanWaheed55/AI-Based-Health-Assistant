import sys

# Read the file
with open('app/presentation/api/v1/auth.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Remove the bad import and the duplicate /me endpoint
new_lines = []
skip_until = None
for i, line in enumerate(lines):
    # Skip the bad import
    if 'from app.presentation.dependencies.auth import CurrentUser' in line:
        continue
    # Skip the /me endpoint (starts at @router.get("/me"))
    if '@router.get(\n    "/me"' in ''.join(lines[i:i+2]) or line.strip().startswith('@router.get(') and i+1 < len(lines) and '"/me"' in lines[i+1]:
        skip_until = 'return current_user'
        continue
    if skip_until and skip_until in line:
        skip_until = None
        continue
    if skip_until:
        continue
    new_lines.append(line)

# Write the file
with open('app/presentation/api/v1/auth.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print('Fixed auth.py')
