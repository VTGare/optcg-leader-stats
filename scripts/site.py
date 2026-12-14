import json, os, re, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs')
page = open(os.path.join(ROOT, 'page/dashboard.html')).read()
sp = json.load(open(os.path.join(ROOT, 'export/sprite.json')))
page = re.sub(r'const SPRITE_IDS = \[.*?\];', f"const SPRITE_IDS = {json.dumps(sp['ids'], separators=(',', ':'))};", page)
page = re.sub(r'const COLS = \d+, ROWS = \d+;', f"const COLS = {sp['cols']}, ROWS = {sp['rows']};", page)
style, body = re.match(r'<style>([\s\S]*?)</style>([\s\S]*)', page).groups()

HEAD = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OPTCG leaders in regional and CS tops</title>
<meta name="description" content="Which One Piece TCG leaders reach the top cut of regionals, Japanese CS events, finals and Worlds from 2022 to 2026, by color, format and region.">
<link rel="preload" href="fonts/noto-sans-latin-var.woff2" as="font" type="font/woff2" crossorigin>
<style>
@font-face{font-family:"Noto Sans";font-style:normal;font-weight:400 800;font-display:swap;src:url(fonts/noto-sans-latin-var.woff2) format("woff2")}
:root{color-scheme:light dark;
--font-sans:"Noto Sans","Segoe UI",system-ui,-apple-system,Roboto,"Hiragino Sans","Noto Sans JP",sans-serif;
--fg:light-dark(#17181c,#ececee);--muted:light-dark(#5c5e68,#a4a5ae);
--bg:light-dark(#f4f4f6,#141416);--panel:light-dark(#fff,#1e1f23);--panel-2:light-dark(#f8f8fa,#25262b);
--line:light-dark(#dcdce2,#34353b);--line-soft:light-dark(#ececf0,#2a2b30);--control-line:light-dark(#8b8c96,#74757f);
--popover:light-dark(#fff,#2a2b30);--shadow:0 8px 24px rgb(0 0 0 / .06);--radius:8px;
--chart-grid:light-dark(#e2e2e8,#34353b);--card-b:light-dark(#1e1e22,#55565f);--label-b:light-dark(#24252b,#45464f);--chart-muted:light-dark(#8b8c96,#74757f)}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.5 var(--font-sans);overflow-x:clip}
::selection{background:light-dark(#17181c,#ececee);color:light-dark(#fff,#17181c)}
main{max-width:1360px;margin:0 auto;padding:0 max(3vw,16px) 64px}
.dash-select{font:inherit;font-size:15px;font-weight:500;color:var(--fg);background-color:var(--panel);border:1px solid var(--control-line);border-radius:6px;padding:8px 32px 8px 12px;min-height:44px;appearance:none;max-width:100%;
background-image:linear-gradient(45deg,transparent 50%,currentColor 50%),linear-gradient(135deg,currentColor 50%,transparent 50%);background-position:calc(100% - 17px) 50%,calc(100% - 12px) 50%;background-size:5px 5px;background-repeat:no-repeat}
footer{max-width:1360px;margin:0 auto;padding:0 max(3vw,16px) 40px;color:var(--muted);font-size:13px}
@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important;scroll-behavior:auto!important}}
'''
html = (HEAD + style + '</style>\n<script src="js/d3.v7.9.0.min.js"></script>\n<script src="js/dash.js"></script>\n</head>\n<body>\n<main>\n'
        + body.strip() + '\n</main>\n<footer>Not affiliated with Bandai or any of the sites the data comes from. '
        'ONE PIECE card images © Eiichiro Oda/Shueisha, Toei Animation, Bandai, via Limitless TCG.</footer>\n</body>\n</html>\n')

if os.path.exists(OUT):
    shutil.rmtree(OUT)
for d in ('js', 'data', 'img', 'fonts'):
    os.makedirs(os.path.join(OUT, d))
open(os.path.join(OUT, 'index.html'), 'w').write(html)
shutil.copy(os.path.join(ROOT, 'site-src/dash.js'), os.path.join(OUT, 'js/dash.js'))
shutil.copy(os.path.join(ROOT, 'vendor/d3.v7.9.0.min.js'), os.path.join(OUT, 'js/d3.v7.9.0.min.js'))
shutil.copy(os.path.join(ROOT, 'export/events.csv'), os.path.join(OUT, 'data/events.csv'))
shutil.copy(os.path.join(ROOT, 'export/entries.csv'), os.path.join(OUT, 'data/entries.csv'))
shutil.copy(os.path.join(ROOT, 'export/field.csv'), os.path.join(OUT, 'data/field.csv'))
shutil.copy(os.path.join(ROOT, 'export/leaders.webp'), os.path.join(OUT, 'img/leaders.webp'))
shutil.copy(os.path.join(ROOT, 'export/faces.webp'), os.path.join(OUT, 'img/faces.webp'))
for f in ('noto-sans-latin-var.woff2', 'OFL.txt'):
    shutil.copy(os.path.join(ROOT, 'vendor/fonts', f), os.path.join(OUT, 'fonts', f))
for k in ('main', 'tc', 'finals', 'tconly'):
    shutil.copy(os.path.join(ROOT, f'share/top-cuts-by-color-{k}.jpg'), os.path.join(OUT, f'img/top-cuts-by-color-{k}.jpg'))
open(os.path.join(OUT, '.nojekyll'), 'w').close()
print(sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(OUT) for f in fs), 'bytes')
