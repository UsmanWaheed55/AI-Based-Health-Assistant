import subprocess
import os

os.chdir(r'e:\AI-Based Health Assistant')

commands = [
    ['git', 'fetch', 'origin'],
    ['git', 'checkout', 'feature/database-auth'],
    ['git', 'pull', 'origin', 'feature/database-auth'],
    ['git', 'checkout', '-b', 'feature/authentication'],
    ['git', 'push', '-u', 'origin', 'feature/authentication']
]

with open('branch_creation_output.txt', 'w') as f:
    for cmd in commands:
        result = subprocess.run(cmd, capture_output=True, text=True)
        f.write(f'Command: {" ".join(cmd)}\n')
        f.write(f'stdout: {result.stdout}\n')
        f.write(f'stderr: {result.stderr}\n')
        f.write(f'returncode: {result.returncode}\n\n')
