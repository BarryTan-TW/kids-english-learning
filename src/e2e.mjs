// End-to-end check of ../index.html opened via file:// with the network off.
// Usage: node e2e.mjs <dir with playwright installed> [chromium|firefox] [screenshot dir]
import {createRequire} from "node:module";
import {mkdtempSync} from "node:fs";
import {tmpdir} from "node:os";
import assert from "node:assert/strict";
const [,,dir,kind="chromium",shots]=process.argv;
const pw=createRequire(dir+"/")("playwright");
const url=new URL("../index.html",import.meta.url).href,profile=mkdtempSync(tmpdir()+"/e2e-");
const opts=kind==="chromium"
  ?{channel:"chrome",args:["--use-fake-device-for-media-stream","--use-fake-ui-for-media-stream","--autoplay-policy=user-gesture-required"]}
  :{firefoxUserPrefs:{"media.navigator.streams.fake":true,"media.navigator.permission.disabled":true}};
const errors=[],requests=[];
let ctx,page;
async function start(){
  ctx=await pw[kind].launchPersistentContext(profile,{...opts,headless:true,viewport:{width:1100,height:860}});
  await ctx.setOffline(true);
  page=ctx.pages()[0]||await ctx.newPage();
  page.on("pageerror",e=>errors.push(e.message));
  page.on("console",m=>m.type()==="error"&&errors.push(m.text()));
  page.on("request",r=>/^https?:/.test(r.url())&&requests.push(r.url()));
  await page.goto(url);
}
const shot=n=>shots&&page.screenshot({path:`${shots}/${kind}-${n}.png`,fullPage:true});
const stored=()=>page.evaluate(()=>JSON.parse(localStorage.getItem("yinyin-phonics-v1")));
const row=n=>page.locator("tr[data-name]").filter({has:page.getByText(n,{exact:true})});
const add=async n=>{await page.fill("#name",n);await page.click("#new button")};
async function answer(right,record){
  const p=await page.evaluate(()=>{const q=me.session.qs[me.session.i];return{...q,i:me.session.i}});
  if(p.k==="speak"){
    if(record){
      await page.click("#rec");await page.waitForSelector("#rec.rec");await page.waitForTimeout(900);await page.click("#rec");
      await page.waitForSelector("[data-r]");assert(await page.isEnabled("#cmp"));
      const len=await page.evaluate(()=>new Promise(r=>{const O=Audio;window.Audio=function(s){const a=new O(s);if(s.startsWith("blob:")){a.addEventListener("playing",()=>r("played"));a.addEventListener("error",()=>r("error"))}return a};document.querySelector("#cmp").click();setTimeout(()=>r("timeout"),6000)}));
      assert.equal(len,"played","recording playback");
    }else await page.click("#nomic");
    await page.click('[data-r="3"]');
  }else await page.click(`.opt[data-i="${right?p.ans:(p.ans+1)%p.opts.length}"]`);
  return p.k;
}
const next=()=>page.click("#next");

await start();
assert.match(await page.textContent("#ranking"),/還沒有勇者/);await shot("1-empty");
// every clip decodes and has a sensible length
const clips=await page.evaluate(async()=>{const c=new OfflineAudioContext(1,1,24000),o=[];for(const [w,m] of [...Object.entries(AUDIO),...Object.entries(PHONES)]){const b=Uint8Array.from(atob(m),x=>x.charCodeAt(0));const d=(await c.decodeAudioData(b.buffer)).duration;if(d<.2||d>1.8)o.push([w,d])}return o});
assert.deepEqual(clips,[],"clip durations");
// every generated question is valid
const bad=await page.evaluate(()=>{const o=[];for(const s of STAGES)for(let n=0;n<200;n++)for(const q of makeQuestions(s)){
  if(q.k==="speak")continue;
  if(new Set(q.opts).size!==q.opts.length||q.ans<0||q.opts.length<2||q.k!=="pair"&&q.opts.length<3)o.push([s.id,q]);
  if(q.k==="picture"&&q.opts.some(w=>!WORDS[w][2]))o.push([s.id,q])}return o.slice(0,5)});
assert.deepEqual(bad,[],"questions");

await add("<b>小明</b>");await page.click("#home");
assert.equal(await page.textContent("td.name"),"<b>小明</b>");
await add("小美");await shot("2-map");
assert.equal(await page.locator(".stage:enabled").count(),1);
await page.click('.stage[data-i="0"]');await shot("3-lesson");
await page.click(".card");
assert(await page.evaluate(()=>new Promise(r=>setTimeout(()=>r(!!current&&current.currentTime>0&&!current.error),500))),"audio plays");
// word splitting: every word renders with its letters and playable sounds
await page.click("#cutw");
assert.deepEqual(await page.evaluate(()=>Object.keys(WORDS).filter(w=>{splitView([w]);const t=[...document.querySelectorAll("#split .tile")];
  return t.map(x=>x.firstChild.data).join("")!==w||[...document.querySelectorAll("#split [data-p],#split [data-s]")].some(x=>!PHONES[x.dataset.p||x.dataset.s])})),[]);
await page.evaluate(()=>splitView(["bag","umbrella","cape"]));
await page.click('#split [data-p="æ"]');
assert(await page.evaluate(()=>new Promise(r=>setTimeout(()=>r(!!current&&current.currentTime>0&&!current.error),250))),"sound plays");
await page.click("#steps");await page.waitForSelector("#split .tile.on");
await page.waitForFunction(()=>document.querySelector("#stip").textContent.startsWith("換你了"),null,{timeout:30000});
await page.click("#sn");await shot("3b-split");await page.click("#steps");
await page.waitForFunction(()=>document.querySelector("#stip").textContent.startsWith("②"),null,{timeout:30000});
await page.click("#sn");await page.waitForTimeout(700); // moving on stops the running lesson
assert.match(await page.textContent("#stip"),/點每一塊/);assert.equal(await page.locator("#split .on").count(),0);
await page.click("#sx");
// pick any word of the stage directly; picking stops the running lesson
await page.click("#cutw");
const picks=page.locator("#split [data-at]"),shown=()=>page.evaluate(()=>[...document.querySelectorAll("#split .tile")].map(x=>x.firstChild.data).join(""));
const names=await picks.allTextContents();
assert.deepEqual(names,await page.evaluate(()=>STAGES[0].words));
await page.click("#steps");await page.waitForSelector("#split .tile.on");
await picks.last().click();await page.waitForTimeout(700);
assert.equal(await shown(),names.at(-1));assert(await page.isDisabled("#sn"));
assert.match(await page.textContent("#stip"),/點每一塊/);assert.equal(await page.locator("#split .on").count(),0);
assert.deepEqual(await page.locator('#split [aria-pressed="true"]').allTextContents(),[names.at(-1)]);await shot("3c-pick");
await page.click("#sp");assert.equal(await shown(),names.at(-2));
assert.deepEqual(await page.locator('#split [aria-pressed="true"]').allTextContents(),[names.at(-2)]);
await page.click("#sx");
await page.click("#start");await shot("4-question");
const kinds=new Set();
for(let i=0;i<4;i++){kinds.add(await answer(i!==1));if(i===1){await shot("5-wrong");await page.click("#cutw");assert(await page.isVisible("#split"));await page.click("#sx")}await next()}
await answer(true,true);await shot("6-speak"); // answered but "next" not pressed
const before=(await stored()).players.find(p=>p.name==="小美").session;
assert.equal(before.i,5);

await ctx.close();await start(); // real browser restart, same profile
assert.match(await row("小美").textContent(),/玩到一半/);await shot("7-ranking");
await row("小美").locator('[data-a="go"]').click();
assert.equal(await page.textContent("#pts"),String(before.score));
assert.deepEqual((await stored()).players.find(p=>p.name==="小美").session.qs,before.qs);
for(let i=5;i<10;i++){kinds.add(await answer(true));await next()}
await page.waitForSelector("#result");await page.waitForTimeout(1100);await shot("8-result");
await page.click("#rank");
assert.equal(await page.locator("td.name").first().textContent(),"小美");

// play every remaining stage to the end
await row("小美").locator('[data-a="go"]').click();
for(let s=1;s<15;s++){
  await page.click(`.stage[data-i="${s}"]`);await page.click("#start");
  for(let i=0;i<10;i++){const k=await answer(true);kinds.add(k);if(s===6&&k==="spell")await shot("9-spell");await next()}
  await page.waitForSelector("#result");await page.click("#map");
}
assert.deepEqual([...kinds].sort(),["listen","pair","picture","speak","spell"]);
assert.match(await page.textContent("#app"),/所有關卡都通過了/);await shot("10-complete");

// restart mid-stage: cancel keeps the session, confirm starts over and keeps the best score
{
  const mei=async()=>(await stored()).players.find(p=>p.name==="小美");
  await page.click('.stage[data-i="0"]');await page.click("#start");
  for(let i=0;i<4;i++){await answer(true);await next()}
  await page.click("#rec");await page.waitForSelector("#rec.rec"); // restart while recording
  const was=await mei();
  await page.click("#restart");await page.click("#dlgNo");assert.deepEqual((await mei()).session,was.session);
  await page.click("#restart");await page.click("#dlgYes");await page.waitForSelector('#q[data-kind="listen"]');
  const now=await mei();
  assert.deepEqual([now.session.stage,now.session.i,now.session.score,now.session.log.length],["1-1",0,0,0]);
  assert.deepEqual(now.done,was.done);assert.equal(await page.textContent("#pts"),"0");
  await answer(true);await page.click("#restart");await page.click("#dlgYes"); // after answering, before "next"
  await page.waitForSelector(".opt:enabled");assert.equal((await mei()).session.i,0);
  await page.click("#back");
}
// a failed stage does not unlock the next one
await page.click("#home");await add("小華");await page.click('.stage[data-i="0"]');await page.click("#start");
for(let i=0;i<10;i++){await answer(false);await next()}
assert.equal(await page.locator("#nextStage").count(),0);await page.click("#map");
assert.equal(await page.locator(".stage:enabled").count(),1);

// existing name asks to continue instead of creating a duplicate
await page.click("#home");await add("小美");await page.click("#dlgYes");await page.click("#back");await page.click("#home");
assert.equal(await page.locator("tr[data-name]").count(),3);
// reset: cancel keeps, confirm clears
await row("小美").locator('[data-a="reset"]').click();await page.click("#dlgNo");
assert.notEqual(await row("小美").locator(".score").textContent(),"0");
await row("小美").locator('[data-a="reset"]').click();await shot("11-dialog");await page.click("#dlgYes");await page.waitForSelector(".stage");
assert.equal(await page.locator(".stage:enabled").count(),1);await page.click("#home");
assert.equal(await row("小美").locator(".score").textContent(),"0");
// delete, persists after reload
await row("小華").locator('[data-a="del"]').click();await page.click("#dlgYes");
await row("小華").waitFor({state:"detached"});await page.reload();assert.equal(await row("小華").count(),0);assert.equal(await page.locator("tr[data-name]").count(),2);
// phone width has no horizontal overflow
await page.setViewportSize({width:375,height:740});await shot("12-phone-home");
await row("小美").locator('[data-a="go"]').click();await page.click('.stage[data-i="0"]');await page.click("#start");await shot("13-phone-question");
assert(await page.evaluate(()=>document.querySelector("#app").scrollWidth<=innerWidth),"phone overflow");
assert.deepEqual(await page.evaluate(()=>Object.keys(WORDS).filter(w=>{splitView([w]);const d=document.querySelector("#split");return d.scrollWidth>d.clientWidth})),[],"phone split overflow");
assert.equal(await page.evaluate(()=>{splitView(["umbrella"]);return document.querySelectorAll("#split [data-at]").length}),0);await shot("14-phone-split");
assert.deepEqual(await page.evaluate(()=>STAGES.filter(s=>{splitView(s.words);const d=document.querySelector("#split");return d.scrollWidth>d.clientWidth}).map(s=>s.id)),[],"phone picker overflow");
await page.evaluate(()=>{document.querySelector("#split").close();splitView(STAGES[0].words)});assert.equal(await page.evaluate(()=>document.querySelector("#split").scrollTop),0);await shot("15-phone-pick");

await ctx.close();
assert.deepEqual(errors,[]);assert.deepEqual(requests,[]);
console.log(kind,"E2E PASS");
