import csv, json, os, sys
from PIL import Image
ids = sorted({r['leader'] for r in csv.DictReader(open('export/entries.csv'))})
W, H, C = 180, 251, 12
rows = (len(ids) + C - 1) // C
sheet = Image.new('RGB', (W * C, H * rows), (20, 20, 20))
for i, id in enumerate(ids):
    p = 'art/' + id + '.webp'
    if not os.path.exists(p):
        p = os.path.join(os.environ.get('ART_CACHE', 'art'), id + '.webp')
    im = Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS)
    sheet.paste(im, ((i % C) * W, (i // C) * H))
sheet.save('export/leaders.webp', quality=82, method=6)
json.dump({'w': W, 'h': H, 'cols': C, 'rows': rows, 'ids': ids}, open('export/sprite.json', 'w'))
print(len(ids), rows, os.path.getsize('export/leaders.webp'))
