import {test,expect} from '@playwright/test'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
const report=pathToFileURL(resolve('../site/update-token-status-2027-01-01.html')).href
test('recorded status replay, caching boundary and responsive layout',async({page})=>{
  const errors:string[]=[];page.on('pageerror',e=>errors.push(e.message))
  await page.emulateMedia({reducedMotion:'reduce'})
  for(const width of [320,390,768,1440]){
    await page.setViewportSize({width,height:900});await page.goto(report)
    const select=page.getByLabel('Choose a recorded scenario')
    await expect(select).toHaveValue('valid')
    await expect(page.locator('.scenario:visible')).toHaveCount(1)
    await expect(page.getByRole('button',{name:'Previous'})).toBeDisabled()
    await select.focus();await page.keyboard.press('ArrowDown')
    await expect(select).toHaveValue('revoked-unpublished')
    await expect(page.locator('.scenario:visible [data-arm="iat-ttl"] .decision')).toHaveText('Stale allow')
    await page.getByRole('button',{name:'Next scenario'}).click()
    await expect(select).toHaveValue('revoked-published-before-fetch-ttl')
    await expect(page.locator('.scenario:visible [data-arm="fetch-ttl"] .decision')).toHaveText('Stale allow')
    await expect(page.locator('.scenario:visible [data-arm="iat-ttl"] .decision')).toHaveText('Status invalid')
    expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBe(width)
    await select.selectOption('revoked-after-ttl')
    await expect(page.locator('.scenario:visible .decision.deny')).toHaveCount(4)
    await select.selectOption('outage-within-cache')
    await expect(page.locator('.scenario:visible [data-arm="iat-ttl"] .decision')).toHaveText('Status valid')
    await page.getByRole('button',{name:'Next scenario'}).click()
    await expect(page.locator('.scenario:visible .decision.hold')).toHaveCount(4)
    await expect(page.getByRole('button',{name:'Next scenario'})).toBeDisabled()
    await page.getByRole('button',{name:'Previous'}).click()
    await expect(select).toHaveValue('outage-within-cache')
  }
  expect(errors).toEqual([])
})
test('all recorded scenarios remain readable without JavaScript',async({browser})=>{
  const page=await browser.newPage({javaScriptEnabled:false,viewport:{width:390,height:900}})
  await page.goto(report)
  await expect(page.locator('.scenario:visible')).toHaveCount(6)
  await expect(page.locator('#replay-controls')).toBeHidden()
  await page.close()
})
