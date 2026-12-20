import {copyFile, readFile} from 'node:fs/promises'
const pages = ['index','guide','playground','benchmarks','settlement']
for (const page of pages) {
  const html = await readFile('dist/'+page+'.html','utf8')
  if (!html.includes('id="content"') || html.includes('/_astro/')) throw Error(page)
}
for (const page of pages) await copyFile('dist/'+page+'.html','../docs/'+page+'.html')
for (const font of ['manrope','ibm-plex-sans']) {
  const dir = 'node_modules/@fontsource-variable/'+font
  await copyFile(dir+'/files/'+font+'-latin-wght-normal.woff2','../docs/'+font+'.woff2')
  await copyFile(dir+'/LICENSE','../docs/'+font+'-LICENSE.txt')
}
