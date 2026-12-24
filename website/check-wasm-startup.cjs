const test = require('node:test');
const assert = require('node:assert/strict');
const {runInNewContext} = require('node:vm');
const source = require('node:fs').readFileSync(
  require('node:path').join(__dirname,'../docs/playground/wasm/runtime.js'),'utf8');

function setup() {
  const workers = [], timers = new Map(), window = {};
  class Worker {
    sent = [];
    constructor() { workers.push(this); }
    terminate() { this.stopped = true; }
    postMessage(data) { this.sent.push(data); }
    respond(data) { this.onmessage({data}); }
  }
  runInNewContext(source, {window, Worker,
    setTimeout(fn, ms) { timers.set(fn,ms); return fn; },
    clearTimeout(fn) { timers.delete(fn); }
  });
  function tick(ms) {
    const fn = [...timers.keys()].find(t=>timers.get(t)===ms);
    assert(fn); timers.delete(fn); fn();
  }
  return {workers, compile:window.browserCompile, timers, tick};
}

test('rapid builds share startup and send only the newest source and fixture',async()=>{
  const {workers, compile, timers} = setup();
  const old = assert.rejects(compile('old'),/Replaced/);
  const current = compile('new','case');
  assert.equal(workers.length,1);
  const [worker]=workers;
  assert.equal(worker.sent.length,0);
  worker.respond({ready:true});
  assert.equal(worker.sent[0].source,'new');
  assert.equal(worker.sent[0].fixture,'case');
  worker.respond({id:2,result:'ELF'});
  await old;
  assert.equal(await current,'ELF');
  assert.equal(timers.size,0);
});
test('a stale result cannot win over the latest edit',async()=>{
  const {workers,compile} = setup();
  const a=assert.rejects(compile('a'),/Replaced/);
  const [worker]=workers;
  worker.respond({ready:true});
  const b=assert.rejects(compile('b'),/Replaced/);
  const c=compile('c');
  worker.respond({id:1,result:'stale'});
  assert.deepEqual(worker.sent.map(r=>r.source),['a','c']);
  worker.respond({id:3,result:'ok'});
  assert.equal(await c,'ok');
  await Promise.all([a,b]);
});
test('startup retries once, ignores stale workers and permits manual recovery',async()=>{
  const {workers,compile,tick,timers} = setup();
  const fail=assert.rejects(compile('test'),/unavailable/);
  workers[0].respond({startupError:'network'});
  tick(400);
  workers[0].respond({ready:true});
  assert.equal(workers[1].sent.length,0);
  workers[1].respond({startupError:'unavailable'});
  await fail;
  assert.equal(timers.size,0);
  const ok=compile('retry');
  workers[2].respond({ready:true});
  workers[2].respond({id:2,result:'done'});
  assert.equal(await ok,'done');
});
test('timeouts stop the worker and compiler errors do not retry',async()=>{
  const {workers,compile,tick,timers}=setup();
  const slow=assert.rejects(compile('slow'),/timed out/);
  tick(45000);
  await slow;
  assert(workers[0].stopped);
  const bad=assert.rejects(compile('bad'),/invalid/);
  workers[1].respond({ready:true});
  workers[1].respond({id:2,error:'invalid'});
  await bad;
  assert.equal(timers.size,0);
});
