"""Emit explicit metadata for standalone pages outside the Astro routes."""
from pathlib import Path
import json, re, html
base = Path(__file__).resolve().parents[1]
for slug,(title,category,description,mark) in json.loads((base/'tools/social-pages.json').read_text()).items():
    path=base/'docs'/slug/'index.html'
    url='https://rootbit.org/'+slug+'/'
    image='https://rootbit.org/cards/'+slug.replace('/','-')+'-v7.png'
    data=path.read_text()
    first,rest=data.split('</title>',1)
    data=re.sub(r'<(?:meta\s+(?:property|name)="(?:og:|twitter:)[^>]*|link\s+rel="canonical"[^>]*)>','',first+'</title>'+rest)
    tags=[f'<link rel="canonical" href="{url}">','<meta property="og:type" content="website">',
          f'<meta property="og:url" content="{url}">','<meta property="og:site_name" content="Rootbit">',
          '<meta name="twitter:card" content="summary_large_image">','<meta name="twitter:site" content="@rootbitlang">']
    for key,value in {'title':title+' · '+category,'description':description,'image':image,'image:alt':title+' — '+category}.items():
        for attr,prefix in [('property','og'),('name','twitter')]:
            tags.append(f'<meta {attr}="{prefix}:{key}" content="{html.escape(value)}">')
    for key,val in [('width','1200'),('height','600'),('type','image/png')]:
        tags.append(f'<meta property="og:image:{key}" content="{val}">')
    data=data.replace('</title>','</title>\n'+'\n'.join(tags),1)
    path.write_text(re.sub(r'\n{3,}', '\n\n', data))
