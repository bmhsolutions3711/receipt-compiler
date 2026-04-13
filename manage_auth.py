#!/usr/bin/env python3
"""
manage_auth.py — Receipt Compiler Auth Management
BMH Solutions LLC

Usage:
  python3 manage_auth.py add email@example.com
  python3 manage_auth.py remove email@example.com
  python3 manage_auth.py list
"""
import sys, hashlib, re, subprocess, os

REPO_DIR   = os.path.dirname(os.path.abspath(__file__))
HTML_FILES = ['index.html', 'timetracker.html', 'summary.html', 'time-summary.html', 'braindump.html', 'dump-summary.html']

def sha256(s):
    return hashlib.sha256(s.encode()).hexdigest()

def get_whitelist(content):
    match = re.search(r'EMAIL_WHITELIST\s*=\s*\[(.*?)\];', content, re.DOTALL)
    if not match:
        return []
    entries = []
    for line in match.group(1).split('\n'):
        line = line.strip().rstrip(',')
        h = re.search(r"'([a-f0-9]{64})'", line)
        c = re.search(r'//\s*(.+)$', line)
        if h:
            entries.append({'hash': h.group(1), 'comment': c.group(1).strip() if c else ''})
    return entries

def build_block(entries):
    lines = ['EMAIL_WHITELIST = [']
    for e in entries:
        lines.append(f"  '{e['hash']}', // {e['comment']}")
    lines.append('];')
    return '\n'.join(lines)

def write_files(entries):
    for fname in HTML_FILES:
        path = os.path.join(REPO_DIR, fname)
        with open(path) as f:
            content = f.read()
        updated = re.sub(r'EMAIL_WHITELIST\s*=\s*\[.*?\];', build_block(entries), content, flags=re.DOTALL)
        with open(path, 'w') as f:
            f.write(updated)
        print(f'  Updated {fname}')
    # Bump SW cache version
    sw_path = os.path.join(REPO_DIR, 'sw.js')
    with open(sw_path) as f:
        sw = f.read()
    m = re.search(r'receipt-compiler-v(\d+)', sw)
    if m:
        new_v = int(m.group(1)) + 1
        with open(sw_path, 'w') as f:
            f.write(sw.replace(m.group(0), f'receipt-compiler-v{new_v}'))
        print(f'  SW cache bumped to v{new_v}')

def git_push(message):
    try:
        subprocess.run(['git', 'add', '-A'], cwd=REPO_DIR, check=True, capture_output=True)
        subprocess.run(['git', 'commit', '-m', message], cwd=REPO_DIR, check=True, capture_output=True)
        r = subprocess.run(['git', 'push'], cwd=REPO_DIR, capture_output=True, text=True)
        print('  Pushed to GitHub Pages' if r.returncode == 0 else f'  Push warning: {r.stderr.strip()}')
    except subprocess.CalledProcessError as e:
        print(f'  Git error: {e}')

def load_entries():
    with open(os.path.join(REPO_DIR, HTML_FILES[0])) as f:
        return get_whitelist(f.read())

def cmd_add(email):
    email = email.strip().lower()
    h = sha256(email)
    print(f'Adding: {email}\nHash:   {h}')
    entries = load_entries()
    if any(e['hash'] == h for e in entries):
        print(f'  Already in whitelist: {email}'); return
    next_num = max((int(e['comment'].replace('authorized user ', '')) for e in entries if e['comment'].startswith('authorized user ')), default=0) + 1
    entries.append({'hash': h, 'comment': f'authorized user {next_num}'})
    write_files(entries)
    git_push(f'Auth: add user to whitelist')
    print(f'Done. {email} now has access.')

def cmd_remove(email):
    email = email.strip().lower()
    h = sha256(email)
    print(f'Removing: {email}')
    entries = load_entries()
    before = len(entries)
    entries = [e for e in entries if e['hash'] != h]
    if len(entries) == before:
        print(f'  Not found in whitelist: {email}'); return
    write_files(entries)
    git_push(f'Auth: remove user from whitelist')
    print(f'Done. {email} access revoked.')

def cmd_list():
    entries = load_entries()
    print(f'Whitelist ({len(entries)} emails):')
    for e in entries:
        print(f'  {e["comment"]}')

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Usage: manage_auth.py add|remove|list [email]'); sys.exit(1)
    action = sys.argv[1].lower()
    if action == 'add':
        cmd_add(sys.argv[2]) if len(sys.argv) > 2 else (print('Missing email'), sys.exit(1))
    elif action == 'remove':
        cmd_remove(sys.argv[2]) if len(sys.argv) > 2 else (print('Missing email'), sys.exit(1))
    elif action == 'list':
        cmd_list()
    else:
        print(f'Unknown action: {action}'); sys.exit(1)
