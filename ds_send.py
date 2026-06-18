import subprocess, time

JS = '''
const {chromium} = require('playwright-core');
(async() => {
  const b = await chromium.connectOverCDP('http://127.0.0.1:9223');
  const pages = b.contexts()[0].pages();
  // Close all extra tabs, keep only the first one
  for (let i = pages.length - 1; i > 0; i--) {
    await pages[i].close();
  }
  const p = pages[0];
  await p.goto('https://chat.deepseek.com/');
  await new Promise(r => setTimeout(r, 2000));
  await p.focus('textarea');
  await p.fill('textarea', '你好');
  await p.keyboard.press('Enter');
  console.log('done');
  process.exit(0);
})();
'''

r = subprocess.run(['node', '-e', JS], capture_output=True, text=True, timeout=30,
                   cwd=r'd:\workspace\workspace_2\chromeMcpTest')
print(r.stdout or r.stderr)
