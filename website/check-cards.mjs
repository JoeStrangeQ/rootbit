import {readFile} from 'node:fs/promises'
import assert from 'node:assert/strict'

const images = new Set()
for (const page of ['index','docs','playground','verification','benchmarks','settlement','beta']) {
  const dir = page === 'index' ? '' : page+'/'
  const url = 'https://rootbit.org/'+dir
  const files = [dir+'index.html']
  if (dir && page!=='beta') files.push((page === 'docs' ? 'guide' : page)+'.html')
  let expected
  for (const file of files) {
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
  assert(image.pathname.startsWith('/cards/'+page+'-'))
  const data = await readFile('../docs'+image.pathname)
  assert(data.length < 5000000 && data.toString('ascii',1,4)==='PNG')
  assert.equal(expected.get('og:image:type'),'image/png')
  for (const [field,offset,size] of [['width',16,1200],['height',20,600]]) {
    assert.equal(data.readUInt32BE(offset),size)
    assert.equal(expected.get('og:image:'+field),String(size))
  }
  images.add(image.href)
}
assert.equal(images.size,7)
console.log('Verified seven social cards across twelve URLs.')
