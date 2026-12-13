"""Render build/colors-*.html to share/ with Windows Chrome from WSL. Run with .venv/bin/python."""
import os, shutil, subprocess
from PIL import Image

CHROME = '/mnt/c/Program Files/Google/Chrome/Application/chrome.exe'
# Chrome on Windows can't read pages through the WSL path without a prompt, so they are staged in Windows Temp.
win_temp = subprocess.run(['cmd.exe', '/c', 'echo %TEMP%'], capture_output=True, text=True, cwd='/mnt/c').stdout.strip()
stage_win = win_temp + '\\optcg-share'
stage = subprocess.run(['wslpath', '-u', stage_win], capture_output=True, text=True).stdout.strip()
os.makedirs(stage + '/build', exist_ok=True)
os.makedirs(stage + '/export', exist_ok=True)
shutil.copy('export/leaders.webp', stage + '/export/leaders.webp')
os.makedirs('share/png', exist_ok=True)

for k in ('main', 'tc', 'finals', 'tconly'):
    shutil.copy(f'build/colors-{k}.html', f'{stage}/build/colors-{k}.html')
    shot = f'{stage_win}\\colors-{k}.png'
    url = 'file:///' + stage_win.replace('\\', '/') + f'/build/colors-{k}.html'
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=2',
                    '--virtual-time-budget=5000', f'--screenshot={shot}', '--window-size=1200,2400', url],
                   capture_output=True, timeout=120)
    im = Image.open(f'{stage}/colors-{k}.png').convert('RGB')
    # Trim the empty dark band below the footer.
    y = im.height - 1
    while y > 0 and max(im.getpixel((x, y))[0] for x in range(0, im.width, 40)) <= 12:
        y -= 1
    im = im.crop((0, 0, im.width, y + 50))
    im.save(f'share/png/top-cuts-by-color-{k}.png', optimize=True)
    im.save(f'share/top-cuts-by-color-{k}.jpg', quality=90)
    print(k, im.size)
