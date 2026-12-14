import csv, json, os, sys
from PIL import Image
ids = {r['leader'] for r in csv.DictReader(open('export/entries.csv'))}
if os.path.exists('export/field.csv'):
    ids |= {r['leader'] for r in csv.DictReader(open('export/field.csv'))}
ids = sorted(ids)
W, H, C = 180, 251, 12
rows = (len(ids) + C - 1) // C
sheet = Image.new('RGB', (W * C, H * rows), (20, 20, 20))
F = 168
faces = Image.new('RGB', (F * C, F * rows), (20, 20, 20))
for i, id in enumerate(ids):
    p = 'art/' + id + '.webp'
    if not os.path.exists(p):
        p = os.path.join(os.environ.get('ART_CACHE', 'art'), id + '.webp')
    im = Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS)
    sheet.paste(im, ((i % C) * W, (i // C) * H))
    # The face sits in the top middle of the card art, above the effect text.
    full = Image.open(p).convert('RGB')
    fw, fh = full.size
    side = round(fw * 0.5)
    x0, y0 = round(fw * 0.19), round(fh * 0.035)
    face = full.crop((x0, y0, x0 + side, y0 + side)).resize((F, F), Image.LANCZOS)
    faces.paste(face, ((i % C) * F, (i // C) * F))
sheet.save('export/leaders.webp', quality=82, method=6)
faces.save('export/faces.webp', quality=70, method=6)
json.dump({'w': W, 'h': H, 'cols': C, 'rows': rows, 'ids': ids}, open('export/sprite.json', 'w'))
print(len(ids), rows, os.path.getsize('export/leaders.webp'), os.path.getsize('export/faces.webp'))
