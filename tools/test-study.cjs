const assert=require("node:assert/strict");
const {clean,metrics,nextStep}=require("../site/assets/study.js");
const steps=[
 {key:"learn-1-1",objective:"1.1",phase:"learn",domain:1},
 {key:"apply-1-1",objective:"1.1",phase:"apply",domain:1},
 {key:"learn-2-1",objective:"2.1",phase:"learn",domain:2},
 {key:"apply-2-1",objective:"2.1",phase:"apply",domain:2},
];
let s=clean({done:{"learn-1-1":true,"apply-1-1":false,"alien":true,"learn-2-1":"true"}},steps);
assert.deepEqual(s.done,{"learn-1-1":true});
assert.deepEqual(metrics(steps,s),{done:1,total:4,topics:0,topicTotal:2});
assert.equal(nextStep(steps,s).key,"apply-1-1");
s.done["apply-1-1"]=true;
assert.deepEqual(metrics(steps,s,1),{done:2,total:2,topics:1,topicTotal:1});
assert.equal(nextStep(steps,s).key,"learn-2-1");
s.done["learn-2-1"]=true;s.done["apply-2-1"]=true;assert.equal(nextStep(steps,s),null);
delete s.done["learn-1-1"];assert.equal(nextStep(steps,s).key,"learn-1-1");
assert.deepEqual(clean(null,steps).done,{});
console.log("Study progression, two-step completion, invalid storage and resume tests passed.");
