const { test } = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const { DeliveryReceiver } = require(path.join(process.env.BOOK_BUILD, 'deliveries.js'));
const tick = () => new Promise(resolve => setImmediate(resolve));
const gate = () => { let resolve; const promise = new Promise(r => { resolve = r; }); return { promise, resolve }; };
async function until(predicate) { for (let i = 0; i < 40; i++) { if (predicate()) return; await tick(); } throw Error('operation did not progress'); }
function adapters() {
  const rows = new Map(); const key = (t, e) => JSON.stringify([t, e]);
  const journal = { finds: [], saves: [], beforeFind: async () => {}, beforeSave: async () => {},
    async find(tenant, event) { this.finds.push(key(tenant, event)); await this.beforeFind(); const r = rows.get(key(tenant, event)); return r && { ...r }; },
    async save(receipt) { this.saves.push({ ...receipt }); await this.beforeSave(); rows.set(key(receipt.tenant, receipt.event), { ...receipt }); }
  };
  const gateway = { calls: [], beforeEmit: async () => {}, async emit(tenant, event) {
    const id = this.calls.push(key(tenant, event)); await this.beforeEmit(tenant, event); return 'ack-' + id;
  }};
  return { rows, journal, gateway, receiver: new DeliveryReceiver(journal, gateway) };
}
test('unit: sends and stores one new receipt', async () => {
  const a = adapters(); const result = await a.receiver.receive('tenant', 'event');
  assert.deepEqual(result, { tenant: 'tenant', event: 'event', acknowledgement: 'ack-1' });
  assert.equal(a.gateway.calls.length, 1); assert.equal(a.journal.saves.length, 1);
});
test('unit: existing persisted receipt bypasses gateway', async () => {
  const a = adapters(); const seed = { tenant: 't', event: 'e', acknowledgement: 'seed' };
  a.rows.set(JSON.stringify(['t', 'e']), seed);
  assert.deepEqual(await a.receiver.receive('t', 'e'), seed);
  assert.equal(a.gateway.calls.length, 0); assert.equal(a.journal.saves.length, 0);
});
test('integration: completed operations release in-flight state and replay journal', async () => {
  const a = adapters(); const first = await a.receiver.receive('t', 'e');
  const persisted = { ...first, acknowledgement: 'journal-updated' }; a.rows.set(JSON.stringify(['t', 'e']), persisted);
  assert.deepEqual(await a.receiver.receive('t', 'e'), persisted);
  assert.equal(a.journal.finds.length, 2); assert.equal(a.gateway.calls.length, 1);
});
test('integration: failures at find emit and save each permit an explicit retry', async () => {
  for (const stage of ['beforeFind', 'beforeEmit', 'beforeSave']) {
    const a = adapters(); const owner = stage === 'beforeEmit' ? a.gateway : a.journal; const error = Error(stage); let fail = true;
    owner[stage] = async () => { if (fail) { fail = false; throw error; } };
    await assert.rejects(a.receiver.receive('t', 'e'), e => e === error);
    assert.equal((await a.receiver.receive('t', 'e')).tenant, 't');
  }
});
test('concurrency: duplicates share entire journal emit save pipeline', { timeout: 1500 }, async () => {
  const a = adapters(); const hold = gate(); a.gateway.beforeEmit = async () => hold.promise;
  const all = Promise.all([a.receiver.receive('t', 'e'), a.receiver.receive('t', 'e'), a.receiver.receive('t', 'e')]);
  await until(() => a.gateway.calls.length > 0); await tick(); await tick(); hold.resolve();
  const results = await all;
  assert.equal(a.journal.finds.length, 1, 'one lookup for overlapping participants');
  assert.equal(a.gateway.calls.length, 1); assert.equal(a.journal.saves.length, 1);
  assert.deepEqual(results[0], results[1]); assert.deepEqual(results[1], results[2]);
});
test('concurrency: find failure shared by participants and cleared for later retry', { timeout: 1500 }, async () => {
  const a = adapters(); const hold = gate(); const error = Error('lookup unavailable'); let fail = true;
  a.journal.beforeFind = async () => { if (fail) { await hold.promise; throw error; } };
  const all = Promise.allSettled([a.receiver.receive('t', 'e'), a.receiver.receive('t', 'e')]);
  await until(() => a.journal.finds.length > 0); await tick(); hold.resolve();
  const results = await all; assert.ok(results.every(r => r.status === 'rejected' && r.reason === error));
  assert.equal(a.journal.finds.length, 1); assert.equal(a.gateway.calls.length, 0);
  fail = false; assert.equal((await a.receiver.receive('t', 'e')).acknowledgement, 'ack-1');
});
test('concurrency: tenant and event keys including delimiters remain independent', { timeout: 1500 }, async () => {
  const a = adapters(); const hold = gate(); a.gateway.beforeEmit = async (t, e) => { if (t === 'a:b' && e === 'c') await hold.promise; };
  const blocked = a.receiver.receive('a:b', 'c'); await until(() => a.gateway.calls.length > 0);
  let receipt; const other = a.receiver.receive('a', 'b:c').then(r => { receipt = r; });
  try { await until(() => receipt); assert.equal(receipt.tenant, 'a'); } finally { hold.resolve(); }
  await Promise.all([blocked, other]);
  await a.receiver.receive('a:b', 'other'); assert.equal(a.gateway.calls.length, 3);
});
