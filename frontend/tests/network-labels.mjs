import {chromium} from 'playwright'
import assert from 'node:assert/strict'
import {mkdir} from 'node:fs/promises'
const browser=await chromium.launch({channel:'msedge',headless:true})
const page=await browser.newPage()
await mkdir('../work/lab-review',{recursive:true})
try{
  for(const [width,height] of [[1366,768],[1920,1080]]){
    await page.setViewportSize({width,height})
    await page.goto(process.env.MC3_BASE_URL||'http://127.0.0.1:8000',{waitUntil:'networkidle'})
    await page.getByTestId('workspace-patterns').click()
    await page.locator('.graph-node text').first().waitFor()
    await page.mouse.move(1,1)
    const hits=await page.evaluate(()=>{
      const labels=[...document.querySelectorAll('.graph-node text')].filter(e=>+e.getAttribute('opacity')>0)
      const shapes=[...document.querySelectorAll('.graph-node path')]
      const conflicts=[]
      for(const [i,label] of labels.entries()){
        const a=label.getBoundingClientRect()
        for(const el of [...labels.slice(i+1),...shapes]){
          const b=el.getBoundingClientRect()
          if(a.left<b.right&&a.right>b.left&&a.top<b.bottom&&a.bottom>b.top)conflicts.push([label.textContent,el.parentElement.dataset.id])
        }
      }
      return [labels.length,conflicts]
    })
    await page.screenshot({path:`../work/lab-review/network-${width}.png`,animations:'disabled'})
    assert.ok(hits[0]>=8);assert.deepEqual(hits[1],[])
    const ratio=await page.evaluate(()=>{
      const boxes=[...document.querySelectorAll('.graph-node path')].map(e=>e.getBoundingClientRect())
      return (Math.max(...boxes.map(b=>b.right))-Math.min(...boxes.map(b=>b.left)))/document.querySelector('.network-stage').clientWidth
    })
    assert.ok(ratio>.60,`graph horizontal occupancy ${ratio}`)
    console.log('PASS network labels',width,hits[0])
  }
}finally{await browser.close()}
