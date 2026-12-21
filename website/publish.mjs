import {copyFile, readFile, mkdir, writeFile} from 'node:fs/promises'
const pages = ['index','guide','playground','benchmarks','settlement','verification']
for (const page of pages) {
  const html = await readFile('dist/'+page+'.html','utf8')
  if (!html.includes('id="content"') || html.includes('/_astro/')) throw Error(page)
}
for (const page of pages) {
  const dir = page === 'guide' ? 'docs' : page
  const route = page === 'index' ? '/' : '/'+dir+'/'
  const dest = '../docs'+route
  await mkdir(dest,{recursive:true})
  await copyFile('dist/'+page+'.html',dest+'index.html')
  if (page === 'index') continue
  // Keep old links usable, including selected examples and chart fragments.
  const html = await readFile(dest+'index.html','utf8')
  const metadata = html.match(/<title>[^<]+<\/title>|<meta (?:name="(?:description|twitter:[^"]+)"|property="og:[^"]+")[^>]*>/g)
  if (!metadata?.some(tag => tag.includes('twitter:image"'))) throw Error('Missing card for '+page)
  await writeFile('../docs/'+page+'.html', `<!doctype html>
<html lang="en"><head><meta charset="utf-8">
${metadata.join('\n')}
<link rel="canonical" href="https://rootbit.org${route}">
<script>location.replace('${route}'+location.search+location.hash)</script>
<noscript><meta http-equiv="refresh" content="0;url=${route}"></noscript></head>
<body><a href="${route}">Continue to Rootbit</a></body></html>
`)
}
for (const font of ['manrope','ibm-plex-sans']) {
  const dir = 'node_modules/@fontsource-variable/'+font
  await copyFile(dir+'/files/'+font+'-latin-wght-normal.woff2','../docs/'+font+'.woff2')
  await copyFile(dir+'/LICENSE','../docs/'+font+'-LICENSE.txt')
}
