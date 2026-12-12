"""Play-test bot for Dino Swamp Hop.
1) The path: 41 stones, specials don't overlap, bridges go forward, gator slides go back, and every slide lands on a plain stone.
2) Questions: every level's dice question has exactly one right answer among distinct choices, and the answer matches the dice.
3) A wrong answer gives a hint and keeps the question open; the right answer moves the dino that many stones.
4) Landing on a bridge, a gator slide, a firefly pad and a dragonfly pad each does the right thing.
5) 40 full games with 1-4 players and random answers all finish with a winner on the nest, turns passing in order.
6) Real clicks: Start, tap to roll, tap answers, Play again, Change players.
Usage: python3 tests/run.py [chrome path] [screenshot folder]"""
import sys, os, glob
from playwright.sync_api import sync_playwright
CH=(sys.argv[1] if len(sys.argv)>1 and sys.argv[1] else (glob.glob('/opt/pw-browsers/chromium-*/chrome-linux/chrome') or ['/usr/bin/google-chrome'])[0])
SHOTS=sys.argv[2] if len(sys.argv)>2 else None
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL='file://'+ROOT+'/index.html'
JS="""
window.start=function(n,levels){ const A=__LP; A.auto=false; A.setup.n=n; levels.forEach((l,i)=>{ A.setup.players[i].level=l; }); A.newGame(); };
window.steps=function(n,dt){ for(let i=0;i<n;i++) __LP.update(dt||1/30); };
window.until=function(ph,max){ let k=0; while(__LP.G.phase!==ph&&k++<(max||3000)) __LP.update(1/30); return __LP.G.phase; };
window.rightIdx=function(){ return __LP.quiz.opts.findIndex(o=>o.ok); };
window.pathCheck=function(){ const A=__LP, out={stones:A.STONES.length,bad:[]};
  const sp=[...Object.keys(A.BRIDGE),...Object.keys(A.GATOR)].map(Number).concat(A.FIRE,A.DRAGON); if(new Set(sp).size!==sp.length) out.bad.push('overlap');
  for(const f in A.BRIDGE){ if(A.BRIDGE[f]<=+f) out.bad.push('bridge back '+f); if(A.kindOf(A.BRIDGE[f])!=='plain') out.bad.push('bridge target '+f); }
  for(const f in A.GATOR){ if(A.GATOR[f]>=+f) out.bad.push('gator fwd '+f); if(A.kindOf(A.GATOR[f])!=='plain') out.bad.push('gator target '+f); }
  for(let i=1;i<A.STONES.length;i++){ const a=A.STONES[i-1],b=A.STONES[i],d=Math.hypot(a.x-b.x,a.y-b.y); if(d<50||d>80) out.bad.push('gap '+i+' '+d.toFixed(0)); }
  return out; };
window.qCheck=function(){ const A=__LP, bad=[]; let r=1; A.rnd=()=>{ r=(r*1103515245+12345)&0x7fffffff; return r/0x7fffffff; };
  for(const lv of ['little','kid','big']) for(let i=0;i<400;i++){ const P={level:lv};
    for(const q of [A.mathQuestion(P),A.oddEvenQuestion(P),A.bonusQuestion(P)]){ const ok=q.opts.filter(o=>o.ok).length, vals=new Set(q.opts.map(o=>o.v));
      if(ok!==1||vals.size!==q.opts.length) bad.push(lv+' '+q.kind+' '+q.text);
      if(q.kind==='math'){ const d=q.dice; let v=d[0]; for(let j=1;j<d.length;j++) v=q.op[j-1]==='+'?v+d[j]:v-d[j]; if(v!==q.ans||v<0||d.some(x=>x<1||x>6)) bad.push('math '+q.text);
        if(lv==='little'&&(d.some(x=>x>3)||q.op.includes('−'))) bad.push('little too hard '+q.text); if(lv==='big'&&v<1) bad.push('big zero '+q.text); } } }
  A.rnd=Math.random; return bad.slice(0,5); };
window.turnTest=function(){ const A=__LP; start(2,['little','kid']); const G=A.G, out={}; out.ready=G.phase; A.roll(); until('ask'); out.ask=!!A.quiz;
  const q=A.quiz, ok=rightIdx(); out.wrong=A.answer((ok+1)%q.opts.length)===false; out.stillOpen=!document.getElementById('ask').hidden; out.counting=document.querySelectorAll('#dice .die.counting').length;
  out.right=A.answer(ok)===true; const p0=G.players[0].pos; let k=0; while(G.phase!=='after'&&k++<900){ if(A.quiz&&!A.quiz.solved) A.answer(rightIdx()); A.update(1/30); } out.moved=G.players[0].pos-p0; out.ans=q.ans; out.okMove=out.moved===q.ans||A.kindOf(q.ans)!=='plain'; until('ready'); out.next=G.cur; return out; };
window.landTest=function(at,from){ const A=__LP; start(1,['kid']); const G=A.G, P=G.players[0]; P.pos=from; G.phase='hop'; G.hopLeft=at-from; G.chain=true; G.t=0;
  let k=0; while(G.phase!=='after'&&G.phase!=='quiz'&&k++<600) A.update(1/30); const out={phase:G.phase,pos:P.pos,kind:A.quiz&&A.quiz.kind};
  if(G.phase==='quiz'){ const q=A.quiz; A.answer(rightIdx()); until('after'); out.after=P.pos; out.ans=q.ans; } return out; };
window.fullGame=function(n,levels,seed){ const A=__LP; let r=seed; const rnd=()=>{ r=(r*1103515245+12345)&0x7fffffff; return r/0x7fffffff; }; A.rnd=rnd; start(n,levels);
  const order=[]; let k=0, wrong=0;
  while(A.G.phase!=='over'&&k++<200000){ const G=A.G; if(G.phase==='ready'){ order.push(G.cur); A.roll(); }
    else if(A.quiz&&!A.quiz.solved){ const i=Math.floor(rnd()*A.quiz.opts.length); if(A.answer(i)===false) wrong++; } A.update(1/30); }
  const G=A.G; let rot=true; for(let i=1;i<order.length;i++) if(order[i]!==(order[i-1]+1)%n) rot=false;
  A.rnd=Math.random; return {over:G.phase==='over',winnerOnNest:G.players[G.winner].pos===A.FINISH,turns:order.length,rot,wrong,pos:G.players.map(p=>p.pos)}; };
0;
"""
fails=0
def check(name,ok,info=''):
    global fails
    print(('PASS ' if ok else 'FAIL ')+name,info)
    if not ok: fails+=1
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CH,args=['--autoplay-policy=no-user-gesture-required'])
    pg=b.new_page(viewport={'width':915,'height':412},device_scale_factor=2)
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL); pg.wait_for_timeout(400); pg.evaluate(JS)
    if SHOTS: os.makedirs(SHOTS,exist_ok=True); pg.screenshot(path=SHOTS+'/1_title.png')
    r=pg.evaluate('pathCheck()'); check('path',r['stones']==41 and not r['bad'],r)
    r=pg.evaluate('qCheck()'); check('questions',not r,r)
    r=pg.evaluate('turnTest()'); check('turn',r['ask'] and r['wrong'] and r['stillOpen'] and r['counting']==2 and r['right'] and r['okMove'] and r['next']==1,r)
    r=pg.evaluate('landTest(5,2)'); check('log bridge',r['phase']=='after' and r['pos']==16,r)
    r=pg.evaluate('landTest(19,15)'); check('gator slide',r['phase']=='after' and r['pos']==2,r)
    r=pg.evaluate('landTest(8,4)'); check('firefly odd/even',r['kind']=='oddeven' and r['after']==8+(2 if r['ans']=='even' else 1),r)
    r=pg.evaluate('landTest(24,20)'); check('dragonfly bonus',r['kind']=='bonus' and r['after']==25,r)
    r=pg.evaluate('landTest(40,37)'); check('finish',r['pos']==40,r)
    bad=[]; turns=[]
    for i in range(40):
        n=1+i%4; lv=[['little','kid','big','little'][(i+j)%4] for j in range(n)]
        r=pg.evaluate('([n,lv,s])=>fullGame(n,lv,s)',[n,lv,i*7+3]); turns.append(r['turns'])
        if not(r['over'] and r['winnerOnNest'] and r['rot']): bad.append(r)
    check('40 full games',not bad,f'turns {min(turns)}-{max(turns)} avg {sum(turns)/len(turns):.0f} '+str(bad[:2]))
    # real clicks
    pg.evaluate("__LP.auto=true; document.getElementById('bHome').click()")
    pg.click('#bStart'); pg.wait_for_timeout(500)
    if SHOTS: pg.screenshot(path=SHOTS+'/2_board.png')
    pg.click('#cv'); pg.wait_for_timeout(1300)
    vis=pg.is_visible('#ask'); check('tap to roll opens question',vis)
    if SHOTS: pg.screenshot(path=SHOTS+'/3_question.png')
    ok=pg.evaluate('rightIdx()'); n=pg.evaluate('__LP.quiz.opts.length')
    pg.click(f'#askA button:nth-child({(ok+1)%n+1})'); pg.wait_for_timeout(300)
    if SHOTS: pg.screenshot(path=SHOTS+'/4_hint.png')
    pg.click(f'#askA button:nth-child({ok+1})'); pg.wait_for_timeout(1500)
    if SHOTS: pg.screenshot(path=SHOTS+'/5_hopping.png')
    pg.wait_for_timeout(4000)
    if pg.evaluate('!!(__LP.quiz && !__LP.quiz.solved)'):
        pg.click(f"#askA button:nth-child({pg.evaluate('rightIdx()')+1})"); pg.wait_for_timeout(4500)
    check('hopped and next turn',pg.evaluate("__LP.G.cur===1 && __LP.G.players[0].pos>0"),pg.evaluate("[__LP.G.phase,__LP.G.players[0].pos]"))
    # firefly screenshot
    pg.evaluate("__LP.auto=false; start(4,['little','kid','big','little']); const G=__LP.G; G.players[1].pos=12; G.players[2].pos=12; G.players[3].pos=30; G.players[0].pos=4; G.phase='hop'; G.hopLeft=4; G.chain=true; until('quiz'); __LP.auto=true;")
    pg.wait_for_timeout(300)
    if SHOTS: pg.screenshot(path=SHOTS+'/6_firefly.png')
    pg.evaluate("__LP.answer(rightIdx())"); pg.wait_for_timeout(3000)
    if SHOTS: pg.screenshot(path=SHOTS+'/7_four_players.png')
    pg.evaluate("__LP.auto=false; start(2,['little','big']); const G=__LP.G; G.players[0].pos=37; G.phase='hop'; G.hopLeft=3; G.chain=true; until('won'); steps(20); __LP.auto=true;")
    pg.wait_for_timeout(200)
    if SHOTS: pg.screenshot(path=SHOTS+'/8_win.png')
    pg.wait_for_timeout(3000)
    check('winner screen',pg.is_visible('#over'),pg.inner_text('#overH'))
    if SHOTS: pg.screenshot(path=SHOTS+'/9_over.png')
    pg.click('#bAgain'); pg.wait_for_timeout(200); check('play again',pg.evaluate("__LP.G.phase==='ready' && __LP.G.players.every(p=>p.pos===0)"))
    pg.click('#bHome'); check('change players',pg.is_visible('#title'))
    check('no page errors',not errs,errs[:3])
    b.close()
print('ALL PASS' if not fails else f'{fails} FAILED')
sys.exit(1 if fails else 0)
