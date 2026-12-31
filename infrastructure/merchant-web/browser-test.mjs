// SPDX-License-Identifier: Apache-2.0
import chromium from '@sparticuz/chromium';
import {chromium as playwright} from 'playwright-core';
const origin=process.argv[2];
if(!/^http:\/\/127\.0\.0\.1:[0-9]+$/.test(origin??''))throw Error('loopback only');
const browser=await playwright.launch({executablePath:await chromium.executablePath(),args:chromium.args,headless:true});
try{
 const page=await browser.newPage({viewport:{width:390,height:844}});
 await page.route('**/*',route=>new URL(route.request().url()).origin===origin?route.continue():route.abort());
 const requests=[];page.on('response',r=>requests.push({path:new URL(r.url()).pathname,status:r.status(),method:r.request().method()}));
 await page.goto(origin);
 const link=await page.locator('link[title="A2A Agent Card"]').getAttribute('href');
 const initial=await page.locator('h1').innerText();
 const button=page.getByRole('link',{name:'Connect an agent'});
 await button.click();
 const review=await page.locator('h1').innerText();
 const authorize=page.getByRole('button',{name:'Authorize test service'});
 await authorize.click();
 if(await page.locator('h1').count()===0)throw Error('Unexpected result: '+await page.locator('body').innerText());
 const heading=await page.locator('h1').innerText();
 const report=JSON.parse(await page.locator('pre').innerText());
 const tx=(await page.locator('section small').innerText()).replace('Transaction: ','');
 const noOverflow=await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth);
 if(process.argv[3])await page.screenshot({path:process.argv[3],fullPage:true});
 console.log(JSON.stringify({browser:browser.version(),link,initial,review,heading,report,transaction:tx,noOverflow,requests}));
}finally{await browser.close();}
