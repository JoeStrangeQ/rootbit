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
  await page.goto(origin + '/docs/')
  await page.locator('.rb-next > a').click()
  await page.waitForURL(origin + '/playground/#fees')
  await page.waitForFunction(() => document.querySelector('#filename')?.textContent === 'fees.root', null, {timeout:60000})
}
