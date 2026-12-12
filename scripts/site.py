import os, re, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs')
page = open(os.path.join(ROOT, 'page/dashboard.html')).read()
page = page.replace('<meta name="dash-one-writer">\n', '').replace('<meta name="dash-form" content="freeform">\n', '')
page = page.replace('/_blob/a297762b2b874543b71ff4744305d83d', 'img/leaders.webp')
style, body = re.match(r'<style>([\s\S]*?)</style>([\s\S]*)', page).groups()

HEAD = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OPTCG leaders in regional and CS tops</title>
<meta name="description" content="Which One Piece TCG leaders reach the top cut of regionals, Japanese CS events, finals and Worlds from 2022 to 2026, by color, format and region.">
<style>
:root{color-scheme:light dark;
--font-anthropic-sans:system-ui,-apple-system,"Segoe UI",Roboto,"Hiragino Sans","Noto Sans JP",sans-serif;
--font-anthropic-serif:Georgia,"Times New Roman","Hiragino Mincho ProN",serif;
--color-fg:light-dark(#1d1d1b,#ecebe6);--color-fg-muted:light-dark(#66655f,#a3a29c);
--color-panel:light-dark(#f2f1ec,#262624);--color-border-line:light-dark(#dedcd5,#3a3936);
--bg:light-dark(#fbfaf7,#1a1a18);
--cds-radius:8px;--cds-font-weight-medium:600;--cds-chart-grid:light-dark(#e2e0d9,#3a3936);
--cds-text-secondary:light-dark(#66655f,#a3a29c);--cds-chart-muted:#999;
--cds-surface-popover:light-dark(#fff,#2a2a28);--cds-border:light-dark(#d5d3cc,#44433f);
--cds-shadow-popover:0 6px 24px rgba(0,0,0,.18)}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--color-fg);font:16px/1.55 var(--font-anthropic-sans);overflow-x:clip}
main{max-width:1240px;margin:0 auto;padding:clamp(20px,4vw,48px) max(4vw,16px) 64px}
.dash-select{font:inherit;font-size:16px;color:var(--color-fg);background:var(--color-panel);border:1px solid var(--color-border-line);border-radius:8px;padding:8px 32px 8px 12px;min-height:44px;appearance:none;
background-image:linear-gradient(45deg,transparent 50%,currentColor 50%),linear-gradient(135deg,currentColor 50%,transparent 50%);background-position:calc(100% - 17px) 50%,calc(100% - 12px) 50%;background-size:5px 5px;background-repeat:no-repeat}
footer{max-width:1240px;margin:0 auto;padding:0 max(4vw,16px) 40px;color:var(--color-fg-muted);font-size:13px}
@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
'''
DL = """<p class="op-sub"><a id="img-dl" href="img/top-cuts-by-color-tc.jpg" download>Download this chart as an image</a> (for the current Events filter, every format and region)</p>
    <div class="cg\""""
body = body.replace('<div class="cg"', DL, 1)
body += """
<script>
{
  const set = () => {
    const t = dash.params().tiers || 'tc';
    document.querySelectorAll('#img-dl').forEach((a) => { a.href = `img/top-cuts-by-color-${t}.jpg`; });
  };
  dash.onData(set);
  set();
}
</script>"""
html = (HEAD + style + '</style>\n<script src="js/d3.v7.9.0.min.js"></script>\n<script src="js/dash.js"></script>\n</head>\n<body>\n<main>\n'
        + body.strip() + '\n</main>\n<footer>Not affiliated with Bandai or any of the sites the data comes from. '
        'ONE PIECE card images © Eiichiro Oda/Shueisha, Toei Animation, Bandai, via Limitless TCG.</footer>\n</body>\n</html>\n')

if os.path.exists(OUT):
    shutil.rmtree(OUT)
for d in ('js', 'data', 'img'):
    os.makedirs(os.path.join(OUT, d))
open(os.path.join(OUT, 'index.html'), 'w').write(html)
shutil.copy(os.path.join(ROOT, 'site-src/dash.js'), os.path.join(OUT, 'js/dash.js'))
shutil.copy(os.path.join(ROOT, 'vendor/d3.v7.9.0.min.js'), os.path.join(OUT, 'js/d3.v7.9.0.min.js'))
shutil.copy(os.path.join(ROOT, 'export/events.csv'), os.path.join(OUT, 'data/events.csv'))
shutil.copy(os.path.join(ROOT, 'export/entries.csv'), os.path.join(OUT, 'data/entries.csv'))
shutil.copy(os.path.join(ROOT, 'export/leaders.webp'), os.path.join(OUT, 'img/leaders.webp'))
for k in ('main', 'tc', 'finals', 'tconly'):
    shutil.copy(os.path.join(ROOT, f'share/top-cuts-by-color-{k}.jpg'), os.path.join(OUT, f'img/top-cuts-by-color-{k}.jpg'))
open(os.path.join(OUT, '.nojekyll'), 'w').close()
print(sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(OUT) for f in fs), 'bytes')
