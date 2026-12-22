// Runs the dashboard script against a stub DOM and checks it against data/economics.json.
// Usage: node scripts/test_dashboard.js
const fs=require('fs'),vm=require('vm'),path=require('path');
const root=path.join(__dirname,'..');
const html=fs.readFileSync(path.join(root,'swiggy-stress-test.html'),'utf8');
const js=html.split('<script>')[1].split('</script>')[0];
const els={};
function el(id){return els[id]||(els[id]={id,_h:'',set innerHTML(v){this._h=v},get innerHTML(){return this._h},set textContent(v){this._h=v},get textContent(){return this._h},children:[],querySelectorAll:()=>[],setAttribute(){},onclick:null,oninput:null})}
const ctx={document:{getElementById:el,querySelectorAll:()=>[]},addEventListener(){},window:{print(){}},console};
vm.createContext(ctx);vm.runInContext(js,ctx);
let fail=0;const ok=(c,m)=>{if(!c){fail++;console.log('FAIL',m)}};
const econ=JSON.parse(fs.readFileSync(path.join(root,'data/economics.json')));
vm.runInContext(`globalThis.__M=MODELS;globalThis.__rows=rowsFor;globalThis.__w=weighted;globalThis.__P=PRESETS;globalThis.__rest=rest`,ctx);
for(const k of ['SO','CH','LC','BB'])for(const [i,sc] of ['pess','base','opt'].entries()){
  const p={};econ.assumptions.filter(r=>r[0]===k).forEach(r=>p[r[1]]=+r[4+i]);
  const js=ctx.__M[k].f(p),py=econ.results[k][sc];
  for(const m in py){const a=js[m],b=py[m];const same=(a===b)||(!isFinite(a)&&b===null)||Math.abs(a-b)<1e-6*Math.max(1,Math.abs(b));ok(same,`${k} ${sc} ${m} js=${a} py=${b}`)}}
const r=ctx.__rest({price:199,food:33,take:8.7,gst:5,labour:15,regular:400,cannib:35});
ok(Math.abs(r.blend-econ.restaurant.blended_per_cover)<1e-6,'restaurant blend');
for(const id of ['tiles','board','bars','teardowns','outputs','tornado','hist','audit','land','tests','src','lens','winner'])ok(el(id).innerHTML.length>20,'rendered '+id);
ok(!/NaN|undefined/.test(Object.values(els).map(e=>e._h).join('')),'no NaN/undefined in rendered HTML');
// winner under every preset
const ideas=vm.runInContext('DATA.ideas',ctx);
for(const [k,w] of Object.entries(ctx.__P)){const s=ideas.map(d=>[d.name,ctx.__w(d,w)]).sort((a,b)=>b[1]-a[1]);console.log(k.padEnd(24),'→',s[0][0],s[0][1].toFixed(1),'| 2nd',s[1][0],s[1][1].toFixed(1),'| 3rd',s[2][0],s[2][1].toFixed(1))}
// interactive handlers: switch model, scenario, edit input
for(const m of ['CH','LC','BB','SO']){ctx.__evt={target:{dataset:{m}}};vm.runInContext('$("modelTabs").onclick(__evt)',ctx);ok(el('outputs').innerHTML.includes(ctx.__M[m].name.split(' (')[0].replace('&','&amp;').slice(0,10)),'model tab '+m)}
ctx.__evt={target:{dataset:{s:'opt'}}};vm.runInContext('$("scenTabs").onclick(__evt)',ctx);ok(el('outputs').innerHTML.includes('Optimistic'),'scenario switch');
ctx.__evt={target:{dataset:{k:'capture'},value:'60'}};vm.runInContext('$("inputs").oninput(__evt)',ctx);ok(el('outputs').innerHTML.includes('(edited)'),'edit input');
ctx.__evt={target:{dataset:{i:'4'},value:'30'}};vm.runInContext('$("weights").oninput(__evt)',ctx);ok(el('winner').innerHTML.startsWith('Leader'),'weight slider');
ctx.__evt={target:{dataset:{p:'Equal weights'}}};vm.runInContext('$("presets").onclick(__evt)',ctx);ok(el('bars').innerHTML.length>100,'preset');
ctx.__evt={target:{dataset:{r:'cannib'},value:'0'}};vm.runInContext('$("rInputs").oninput(__evt)',ctx);ok(el('rOut').innerHTML.includes('₹95'),'restaurant calc edit');
console.log(fail?`${fail} FAILURES`:'ALL TESTS PASSED');process.exit(fail?1:0);
