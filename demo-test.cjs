const {falseApproval:f,votePolicies:v}=require('./site/lab.js');
const assert=require('node:assert/strict');
for(const [shared,expectedPercent] of [[0,.008],[.1,.3272],[.5,1.604],[1,3.2]]) {
  assert(Math.abs(f(.95,shared)*100-expectedPercent)<1e-10);
}
for (const a of [.9,.95,.99]) {
  assert(f(a,0)<f(a,.5));assert(f(a,.5)<f(a,1));
}
assert.throws(()=>f(.95,1.1),RangeError);assert.throws(()=>f(NaN,.5),RangeError);
let tested=0;
for (const a of ['yes','no','missing']) for (const b of ['yes','no','missing']) for(const c of ['yes','no','missing']) for(const prior of [true,false]) {
  const r=v(prior,[a,b,c]),yes=[a,b,c].filter(x=>x==='yes').length,present=[a,b,c].filter(x=>x!=='missing').length;
  assert.equal(r.allThree,prior&&present===3&&yes>=2);
  assert.equal(r.fixedTwo,prior&&yes>=2);
  assert.equal(r.availableMajority,prior&&yes*2>present);
  tested++;
}
assert.throws(()=>v(true,['yes','wrong','missing']),TypeError);
console.log('EXP-010 archived reference values match; '+tested+' EXP-030 normalized witness/backup combinations passed. These are teaching-model tests, not a reproduction of the Python lab.');
