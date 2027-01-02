import { useEffect, useState } from 'react'
import { Button } from './components/ui/button'
import { Badge } from './components/ui/badge'

type Evidence = {id:string,title:string,href:string}
type Claim = {id:string,title:string,status:string,summary:string,evidence:Evidence[],next:string}
type Experiment = {id:string,title:string,summary:string,limits:string,href:string,status:string,reason?:string,successor?:string,successorHref?:string}
type Snapshot = {schema:string,updated:string,verdict:{label:string,detail:string},counts:{active:number,archived:number,open:number,total:number},stages:{title:string,status:string,detail:string}[],claims:Claim[],priorities:{rank:number,title:string,reason:string,acceptance:string,href:string}[],active:Experiment[],archive:Experiment[],latest:{id:string,title:string,summary:string,href:string},update:string}

const arrow = <span aria-hidden="true">↗</span>
const glyph = <span className="brand-mark" aria-hidden="true"><i/><i/><i/></span>
function statusClass(s:string) {
  return /open|unproved|pending|partial|hold|not-demonstrated/i.test(s)?'pending': /archive|historic/i.test(s)?'archived':'neutral'
}
function Status({children}:{children:string}) {
  return <Badge variant="outline" className={'status '+statusClass(children)}>{children.replaceAll('-', ' ').replace(/^./, x=>x.toUpperCase())}</Badge>
}
const replay = [
  {name:'Discover',scope:'Website → client',text:'A client reads a declared service and the machine-readable terms.',code:'service: reserve equipment'},
  {name:'Agree',scope:'Client ↔ business',text:'Both parties confirm the same explicit resource, currency and time window.',code:'terms: exact · versioned'},
  {name:'Authorize',scope:'Permission → commitment',text:'The receiver must see both an authorized grant and merchant commitment.',code:'permission + commitment'},
  {name:'Observe',scope:'Receiver → verifier',text:'A booking record provides limited evidence. It does not establish physical pickup.',code:'booking observed ≠ pickup'}
]
function Replay() {
  const [step,setStep]=useState(0)
  return <div className="replay-panel">
    <div className="panel-bar"><span><i className="tiny-dot"/> TRANSACTION PATH</span><span>LOCAL ILLUSTRATION</span></div>
    <div className="diagram">
      <div className="node"><span className="node-icon">↗</span><strong>Any client</strong><small>Your choice of agent</small></div>
      <div className="connector"><i/><i/><i/><i/><i/></div>
      <div className="node"><span className="node-icon business">▦</span><strong>Any business</strong><small>Its own systems</small></div>
    </div>
    <div className="sequence" aria-label="Illustrated transaction stages">
      {replay.map((r,i)=><button key={r.name} className={step===i?'current':''} onClick={()=>setStep(i)} aria-pressed={step===i}><span>0{i+1}</span>{r.name}</button>)}
    </div>
    <div className="replay-readout" aria-live="polite">
      <div><p className="eyebrow">{replay[step].scope}</p><strong>{replay[step].text}</strong></div>
      <code>{replay[step].code}</code>
    </div>
    <div className="panel-footer"><span>Illustration, not a live transaction.</span><a href="EXP-043-v1.html#agency-replay">Recorded local evidence {arrow}</a></div>
  </div>
}
function SectionHead({index,title,subtitle}:{index:string,title:string,subtitle:string}) {
  return <div className="section-head"><span className="section-no">{index}</span><div><h2>{title}</h2><p>{subtitle}</p></div></div>
}
function ExperimentRow({item,archive=false}:{item:Experiment,archive?:boolean}) {
  return <li className="experiment-row"><div className="experiment-id">{item.id}</div><div><a className="experiment-link" href={item.href}>{item.title} <span aria-hidden="true">↗</span></a><p>{item.summary}</p>{(archive?item.reason:item.limits)&&<small>{archive?item.reason:item.limits}</small>}{archive&&item.successor&&item.successorHref&&<small>Later evidence: <a className="inline-link" href={item.successorHref}>{item.successor} {arrow}</a></small>}</div><Status>{item.status}</Status></li>
}
function App() {
  const [data,setData]=useState<Snapshot|null>(null)
  const [error,setError]=useState(false)
  const [archive,setArchive]=useState(location.pathname.endsWith('/archive.html')||location.hash==='#archive')
  const [query,setQuery]=useState('')
  const [allClaims,setAllClaims]=useState(false)
  const [allActive,setAllActive]=useState(false)
  useEffect(()=>{let active=true;fetch('./research-snapshot.json').then(r=>{if(!r.ok)throw Error();return r.json()}).then(d=>{if(d.schema!=='outcome-commons-snapshot-v1')throw Error();if(active)setData(d)}).catch(()=>{if(active)setError(true)});return()=>{active=false}},[])
  useEffect(()=>{const change=()=>setArchive(location.pathname.endsWith('/archive.html')||location.hash==='#archive');window.addEventListener('hashchange',change);return()=>window.removeEventListener('hashchange',change)},[])
  useEffect(()=>{document.title=archive?'Research archive · Outcome Commons':'Outcome Commons · Research in the open'},[archive])
  const featuredClaims=['novelty','semantic-portability','fulfillment','friction','administration']
  const shownClaims=data?.claims.filter(c=>allClaims||featuredClaims.includes(c.id))??[]
  const archiveItems=data?.archive.filter(x=>[x.id,x.title,x.summary,x.reason].join(' ').toLowerCase().includes(query.toLowerCase()))??[]
  return <>
    <a className="skip-link" href="#main">Skip to content</a>
    <header className="site-header"><div className="wrap nav">
      <a href="index.html" className="brand">{glyph}<span>outcome<span className="brand-muted"> commons</span></span></a>
      <nav aria-label="Main navigation"><a href="index.html" aria-current={!archive?'page':undefined}>Research</a><a href="architecture.html">Architecture</a><a href="concept.html">Demo</a><a href="archive.html" aria-current={archive?'page':undefined}>Archive</a></nav>
      <a className="repo-link" href="https://github.com/wizzacx/outcome-lab">GitHub {arrow}</a>
    </div></header>
    <main id="main" className="wrap">
      {archive ? <>
        <div className="archive-intro"><p className="eyebrow">RESEARCH RECORD / ARCHIVE</p><h1>The research archive.</h1><p>Earlier studies remain public. The archive preserves the evidence, even when a later test supersedes the original scope.</p><a className="inline-link" href="lab.html">Historical interactive simulator {arrow}</a></div>
        {data && <><div className="archive-toolbar"><label htmlFor="archive-search">Filter {data.counts.archived} archived studies</label><input id="archive-search" placeholder="Search title, ID or finding" type="search" value={query} onChange={e=>setQuery(e.target.value)}/></div><p role="status" className="results-count">{archiveItems.length} matching experiments</p>{archiveItems.length? <ul className="experiments">{archiveItems.map(x=><ExperimentRow key={x.id} item={x} archive/>)}</ul>:<div className="archive-cta"><div><h3>No matching studies.</h3><p>Try an experiment ID or a more general term.</p></div><Button variant="outline" onClick={()=>setQuery("")}>Clear search</Button></div>}</>}
      </> : <>
        <section className="hero">
          <div className="hero-copy"><p className="eyebrow"><i className="tiny-dot"/> OPEN RESEARCH / AGENTIC TRANSACTIONS</p>
          <h1>One button.<br/>Any agent.<br/><em>A traceable outcome.</em></h1>
          <p className="hero-lede">Can businesses transact across different systems, with a user's permission, and a verifiable record of what actually happened?</p>
          <Button asChild size="lg" className="hero-action"><a href="#findings">Explore the findings <span aria-hidden="true">↓</span></a></Button>
          <p className="hero-note">Goal: independent of the AI provider, not of agreed meaning.</p>{data&&<p className="mobile-verdict"><span>Current verdict</span> {data.verdict.label}</p>}</div>
          <Replay/>
        </section>
        {data && <>
          <section className="verdict" id="findings" aria-labelledby="verdict-title"><div className="verdict-title"><span className="eyebrow">CURRENT RESEARCH VERDICT</span><h2 id="verdict-title">{data.verdict.label}</h2></div><div><p>{data.verdict.detail}</p><a href={data.latest.href} className="inline-link">Latest experiment · {data.latest.id} {arrow}</a><span className="update-link"> · <a href={data.update} className="inline-link">{data.update==='update-token-status-2027-01-01.html'?'Try the credential-status replay':'Research update'} {arrow}</a></span>{data.update!=='update-token-status-2027-01-01.html'&&<span className="update-link"> · <a href="update-token-status-2027-01-01.html" className="inline-link">Try the credential-status replay {arrow}</a></span>}</div></section>
          <div className="research-meta"><span>Evidence updated {data.updated}</span><span>{data.counts.active} active · {data.counts.archived} archived · {data.counts.open} open questions</span></div>
          <section className="research-section" aria-label="What a transaction needs"><SectionHead index="01" title="What a transaction needs" subtitle="A shared boundary, not a shared internal system."/><div className="stage-grid" id="stage-heading">{data.stages.map((s,i)=><article key={s.title} className="stage"><span className="stage-num">0{i+1}</span><h3>{s.title}</h3><Status>{s.status}</Status><p>{s.detail}</p></article>)}</div><a href="architecture.html" className="inline-link">Read the architecture {arrow}</a></section>
          <section className="research-section"><SectionHead index="02" title="Evidence, not assumptions." subtitle="What we can support today, and what remains to be tested."/>
            <div className="claims">{shownClaims.map(c=><article key={c.id} className="claim"><div className="claim-title"><Status>{c.status}</Status><h3>{c.title}</h3></div><div><p>{c.summary}</p>{c.next&&<p className="next-test"><strong>Next test:</strong> {c.next}</p>}<div className="evidence-links">{c.evidence.map(e=><a key={e.id} href={e.href} title={e.title}>{e.id} {arrow}</a>)}</div></div></article>)}</div><Button variant="outline" className="disclosure" aria-expanded={allClaims} onClick={()=>setAllClaims(v=>!v)}>{allClaims?"Show key claims":"See all "+data.claims.length+" research claims"} <span aria-hidden="true">{allClaims?"−":"+"}</span></Button>
          </section>
          <section className="research-section priorities"><SectionHead index="03" title="What we test next" subtitle="The next experiment must close a real gap, not repeat a demonstration."/>
            {data.priorities.map(p=><article className="priority" key={p.rank}><span className="rank">{String(p.rank).padStart(2,'0')}</span><div><h3><a href={p.href}>{p.title} {arrow}</a></h3><p>{p.reason}</p><small>Acceptance: {p.acceptance}</small></div></article>)}
          </section>
          <section className="research-section" id="experiments"><SectionHead index="04" title="Active experiments" subtitle="The current evidence chain. Superseded findings remain in the archive."/>
            <ul className="experiments">{(allActive?data.active:data.active.slice(0,4)).map(x=><ExperimentRow key={x.id} item={x}/>)}</ul>{data.active.length>4&&<Button variant="outline" className="disclosure" aria-expanded={allActive} onClick={()=>setAllActive(v=>!v)}>{allActive?"Show latest four":"See all "+data.active.length+" active experiments"} <span aria-hidden="true">{allActive?"−":"+"}</span></Button>}
            <div className="archive-cta"><div><h3>The complete record.</h3><p>{data.counts.archived} earlier experiments, retained for reproducibility.</p></div><Button variant="outline" asChild><a href="archive.html">Browse archive {arrow}</a></Button></div>
          </section>
        </>}
      </>}
      {!data && <div id="findings" className="loading" role="status">{error?<><h2>Evidence unavailable</h2><p>The snapshot could not be loaded. Review the repository for the full research record.</p><a href="https://github.com/wizzacx/outcome-lab">Open repository {arrow}</a></>:<p>Loading the research record…</p>}</div>}
    </main>
    <footer className="site-footer"><div className="wrap"><div className="footer-brand">{glyph}<strong>Outcome Commons</strong><p>Research led by Mayank Badole.</p></div><div><a href="architecture.html">Architecture</a><a href="concept.html">Demo</a><a href="archive.html">Archive</a><a href="docs/paper/outcome-commons-manuscript.pdf">Research paper (PDF)</a><a href="https://github.com/wizzacx/outcome-lab">GitHub {arrow}</a></div><p>Software · <a href="COPYRIGHT.md">Apache 2.0 and rights</a><br/>Experimental infrastructure, not a production network.</p></div></footer>
  </>
}
export default App
