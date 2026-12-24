import assert from 'node:assert/strict'
import { chromium } from 'playwright'

const base = process.env.MC3_BASE_URL || 'http://127.0.0.1:8000'
const browser = await chromium.launch({ channel: 'msedge', headless: true })
const page = await browser.newPage({ viewport: { width: 1366, height: 768 } })
const enter = page.getByRole('button', { name: 'Boss 身份假设', exact: true })
const exit = page.getByRole('button', { name: 'Nadia 行动追踪', exact: true })
const request = '**/api/temporal/heatmap?entity_id=Elise&*'
try {
  await page.goto(base)
  await page.getByTestId('case-stage-1').click()
  await page.route(request, route => route.abort())
  await enter.click()
  await page.locator('.hyp-status[role=alert]').waitFor()
  await page.unroute(request)
  await page.getByRole('button', { name:'重新读取', exact:true }).click()
  await page.locator('.hyp-trends').waitFor()
  assert.deepEqual(await page.locator('.hyp-trend span').allTextContents(), ['25 → 5 条', '6 → 20 条'])

  const ids = [21, 529, 535, 647, 727, 866, 724].map(n => 'Event_Communication_' + n)
  const { items } = await (await page.request.get(base + '/api/messages?ids=' + ids.join(','))).json()
  for (const [name, pairs] of [
    ['Nadia Conti', [[21, 529], [21, 535], [866, 535]]],
    ['Elise', [[21, 647], [21, 727], [866, 724]]],
  ]) {
    await page.locator('.hyp-rail fieldset').first().getByRole('button', { name:new RegExp(name) }).click()
    assert.equal(await page.locator('.hyp-trend strong').last().innerText(), name)
    for (const [index, pair] of pairs.entries()) {
      await page.locator('.hyp-samples button').nth(index).click()
      for (const [side, id] of pair.entries()) {
        const expected = items.find(m => m.id === 'Event_Communication_' + id)
        const article = page.locator('.hyp-pair article').nth(side)
        assert.equal(await article.locator('p').innerText(), expected.content)
        assert.equal(await article.locator('h3').innerText(), expected.sender + ' → ' + expected.receiver)
        const path = await page.locator('.hyp-scroll path[marker-end]').nth(side).getAttribute('d')
        const [,y1,,y2] = path.match(/\d+/g).map(Number)
        assert.equal(y1 < y2, expected.sender === (side ? name : 'Boss'))
        await page.locator('.hyp-link').nth(side).focus()
        await page.keyboard.press('Enter')
        assert(await article.evaluate(el => el === document.activeElement))
      }
    }
  }
  await exit.click()
  assert.equal(await page.getByTestId('case-stage-1').getAttribute('aria-pressed'), 'true')
  await enter.click()
  assert.equal(await page.locator('.hyp-pair article:last-child header strong').innerText(), '#724')
  for (const width of [1920, 1366, 390]) {
    await page.setViewportSize({ width, height: 844 })
    assert(await page.locator('.case-study').evaluate(el => el.scrollWidth <= el.clientWidth))
  }
  console.log('PASS Two candidate hypotheses, six pairs, graph directions, weekly counts, exact source text, keyboard focus, retry, retained state and responsive layout')
} finally {
  await browser.close()
}
