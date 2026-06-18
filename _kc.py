"""Kill specific Chrome instances by role.
Usage:
  python _kc.py user         # kill user's daily Chrome (no debug port)
  python _kc.py user-debug   # kill user's debug Chrome (9223)
  python _kc.py user-all     # kill ALL user Chrome (daily + debug)
  python _kc.py ai           # kill AI's debug Chrome (9222, .chrome-mcp-profile)
  python _kc.py all          # kill all Chrome
"""
import subprocess, re, sys

target = sys.argv[1] if len(sys.argv) > 1 else 'user'

r = subprocess.run(
    'wmic process where name="chrome.exe" get ProcessId,CommandLine',
    capture_output=True, timeout=10, shell=True,
    encoding='gbk', errors='replace'
)

killed = []

for line in r.stdout.split('\n'):
    m = re.search(r'(\d+)\s*$', line.strip())
    if not m:
        continue
    pid = m.group(1)
    is_main = '--type=' not in line

    if target == 'all':
        if is_main:
            subprocess.run('taskkill /PID '+pid+' /F /T', shell=True, timeout=10)
            killed.append(pid)

    elif target == 'ai':
        # AI Chrome: .chrome-mcp-profile, port 9222
        if is_main and '.chrome-mcp-profile' in line:
            subprocess.run('taskkill /PID '+pid+' /F /T', shell=True, timeout=10)
            killed.append(pid)
            break

    elif target == 'user':
        # Daily Chrome: default profile, NO debug port
        if is_main and '--profile-directory' in line and '.chrome-mcp-profile' not in line and '.chrome-debug-profile' not in line and 'remote-debugging-port' not in line:
            subprocess.run('taskkill /PID '+pid+' /F /T', shell=True, timeout=10)
            killed.append(pid)
            break

    elif target == 'user-debug':
        # Debug Chrome: .chrome-debug-profile, port 9223
        if is_main and '.chrome-debug-profile' in line:
            subprocess.run('taskkill /PID '+pid+' /F /T', shell=True, timeout=10)
            killed.append(pid)
            break

    elif target == 'user-all':
        # Both daily + debug user Chrome
        if is_main and ('.chrome-debug-profile' in line or ('--profile-directory' in line and '.chrome-mcp-profile' not in line)):
            subprocess.run('taskkill /PID '+pid+' /F /T', shell=True, timeout=10)
            killed.append(pid)

if killed:
    print(f'{target}: {",".join(killed)}')
else:
    print(f'{target}: none found')
