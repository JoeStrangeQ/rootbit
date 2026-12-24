// Run from a local Playwright environment against the generated site.
const assert = require('node:assert/strict')
module.exports = async function checkInteractions(page, origin) {
  for (const route of ['', 'docs/', 'playground/', 'verification/', 'benchmarks/', 'settlement/']) {
    await page.setViewportSize({width:390, height:844})
    await page.goto(origin + '/' + route)
    if (route) {
      const next = page.locator('.rb-next > a')
      assert(await next.isVisible(), route)
      assert.notEqual(await next.getAttribute('href'), '/' + route)
    }
    const menu = page.locator('#toggle')
    await menu.focus()
    await page.keyboard.press('Enter')
    await page.keyboard.press('Tab')
    assert(await page.locator('#navigation a').first().evaluate(a => a === document.activeElement),route)
    await page.keyboard.press('Shift+Tab')
    assert(await menu.evaluate(b => b === document.activeElement),route)
    await page.keyboard.press('Tab')
    await page.keyboard.press('Escape')
    assert.equal(await menu.getAttribute('aria-expanded'),'false')
    assert(await menu.evaluate(b => b === document.activeElement),route)
    await page.setViewportSize({width:1440,height:900})
    await page.waitForFunction(()=>document.querySelector('#navigation').nextElementSibling?.id==='searchOpen')
    await page.keyboard.press('Control+k')
    const input = page.locator('#finder input')
    for (const [query, target] of [
      ['compute units', '/benchmarks/'], ['ELF size', '/benchmarks/'],
      ['step debugger', '/playground/'], ['proofs', '/verification/'],
      ['historical settlement benchmarks', '/settlement/']
    ]) {
      await input.fill(query)
      assert.equal(await page.locator('#finder a:visible').first().getAttribute('href'), target)
    }
    await page.locator('.rb-facets').getByText('Shortcuts',{exact:true}).click()
    await input.fill('receipt claim')
    assert.equal(await page.locator('#finder a:visible').first().getAttribute('href'), '/benchmarks/#claim')
    await page.locator('.rb-facets').getByText('All',{exact:true}).click()
    await input.fill('observatory')
    await page.keyboard.press('ArrowDown')
    assert.equal(await page.locator('#finder a:focus').getAttribute('href'), '/explore/')
    await page.keyboard.press('Escape')
    await page.locator('#finder').waitFor({state:'hidden'})
    if (!route) {
      const sheet = await page.locator('.sheet').last().textContent()
      const rateBound = '01 1b 03 08 00 01 10 27'
      assert((await page.locator('.sheet').nth(1).textContent()).includes(rateBound))
      assert.match(sheet,/024\s+ld64 r2, \[r1\+10360\]/)
      assert.match(sheet,/025\s+mov r0, r2/)
      assert.match(sheet,/027\s+if r0 > 10000 goto error_13/)
      assert(!sheet.includes('023 '))
      assert.match(await page.locator('.flight article').last().textContent(), /Instruction 27/)
      for (const [index, literal] of ['10000', rateBound, 'if r0 > 10000 goto error_13'].entries()) {
        await page.locator('.choose button').nth(index).click()
        assert((await page.locator('.focus-line').textContent()).includes(literal))
        if (index === 2) {
          await page.setViewportSize({width:320,height:750})
          await page.locator('.choose button').nth(2).click()
          assert(await page.locator('.focus-line').evaluate(row => row.offsetWidth <= row.parentElement.clientWidth + row.parentElement.scrollLeft + 1))
          await page.setViewportSize({width:1440,height:900})
        }
      }
      await page.locator('.examples button').nth(1).click()
      assert.equal(await page.locator('#stored').innerText(), '10,000')
      await page.locator('.examples button').last().click()
      assert.equal(await page.locator('#request').innerText(), '10,001')
      assert.equal(await page.locator('#stored').innerText(), '25')
      assert.match(await page.locator('output').innerText(), /error 13.*config.fee = 25/)
    }
  }
  await page.goto(origin + '/benchmarks/')
  assert.equal(await page.locator('#opColumns button').count(), 14)
  await page.locator('#opColumns button').nth(2).click()
  assert.equal(await page.locator('#operation').evaluate(el => el.selectedIndex), 3)
  await page.selectOption('#metric','bytes')
  assert(await page.locator('#opMap').isHidden())
  await page.locator('[data-id="shared"]').click()
  assert.equal(await page.inputValue('#metric'), 'mean')
  await page.locator('[data-id="stress"]').click()
  await page.locator('#opColumns button').first().click()
  await page.locator('#opAll').click()
  assert.equal(await page.inputValue('#operation'), 'All paired operations')
  await page.goto(origin + '/docs/')
  const source=await page.locator('.lesson-code code').textContent()
  await page.locator('.lesson-steps button').nth(4).click()
  assert.match(await page.locator('.lesson-line.is-current').textContent(),/Bps\(requested\)/)
  assert.equal(await page.locator('.lesson-code code').textContent(),source)
  await page.locator('.rb-next > a').click()
  await page.waitForURL(origin + '/playground/#fees')
  await page.waitForFunction(() => document.querySelector('#filename')?.textContent === 'fees.root', null, {timeout:60000})
  await page.waitForFunction(()=>!document.querySelector('#save').disabled,null,{timeout:60000})
  const quick=page.locator('.output-rail')
  await quick.locator('[data-view="debug"]').click()
  await page.locator('#next').click()
  await quick.locator('[data-view="trace"]').click()
  await quick.locator('[data-view="debug"]').click()
  assert.equal(await page.inputValue('#cursor'),'1')
  assert(await page.locator('#stepMap i').count()>0)
}
