import {readFile, readdir} from 'node:fs/promises'
import assert from 'node:assert/strict'

const images = new Set()
const routes = (await readdir('../docs',{recursive:true})).filter(path=>path==='index.html'||path.endsWith('/index.html'))
const pages = routes.map(route=>route==='index.html'?'index':route.slice(0,-11))
let count=0
for (const page of pages) {
  const dir = page === 'index' ? '' : page+'/'
  const url = 'https://rootbit.org/'+dir
  const files = [dir+'index.html']
  if (['docs','benchmarks','playground','verification','settlement'].includes(page)) files.push((page === 'docs' ? 'guide' : page)+'.html')
  let expected
  for (const file of files) {
    count++
    const head = (await readFile('../docs/'+file,'utf8')).split('</head>')[0]
    const tags = new Map()
    for (const [,key,value] of head.matchAll(/<meta (?:property|name)="((?:og|twitter):[^"]+)" content="([^"]*)"/g)) {
      assert(!tags.has(key) && value, file+' '+key)
      tags.set(key,value)
    }
    assert.equal(tags.get('og:url'),url)
    assert(head.includes('rel="canonical" href="'+url+'"'))
    assert.equal(tags.get('twitter:card'),'summary_large_image')
    for (const key of ['title','description','image','image:alt']) {
      assert(tags.has('og:'+key),file+' '+key)
      assert.equal(tags.get('twitter:'+key),tags.get('og:'+key))
    }
    if (expected) assert.deepEqual(tags,expected)
    expected = tags
  }
  const image = new URL(expected.get('og:image'))
  assert.equal(image.origin,'https://rootbit.org')
  assert(image.pathname.startsWith('/cards/'+page.replace('/','-')+'-'))
  const data = await readFile('../docs'+image.pathname)
  assert(data.length < 5000000 && data.toString('ascii',1,4)==='PNG')
  assert.equal(expected.get('og:image:type'),'image/png')
  for (const [field,offset,size] of [['width',16,1200],['height',20,600]]) {
    assert.equal(data.readUInt32BE(offset),size)
    assert.equal(expected.get('og:image:'+field),String(size))
  }
  images.add(image.href)
}
assert.equal(images.size,pages.length)
console.log('Verified',images.size,'cards across',count,'URLs.')
