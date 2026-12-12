const { test } = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const { ReservationService, CapacityExceeded } = require(path.join(process.env.BOOK_BUILD, 'reservations.js'));
const tick = () => new Promise(resolve => setImmediate(resolve));
const gate = () => { let resolve; const promise = new Promise(r => { resolve = r; }); return { promise, resolve }; };
async function until(predicate) { for (let i = 0; i < 40; i++) { if (predicate()) return; await tick(); } throw Error('operation did not progress'); }
function store() {
  const rows = []; let sequence = 0;
  return { rows, countCalls: [], insertCalls: [], beforeCount: async () => {}, beforeInsert: async () => {},
    async count(resource) { this.countCalls.push(resource); await this.beforeCount(resource); return rows.filter(r => r.resource === resource).length; },
    async insert(resource, customer) { this.insertCalls.push(resource); await this.beforeInsert(resource); const row = { id: String(++sequence), resource, customer }; rows.push(row); return { ...row }; }
  };
}
test('unit: returns the adapter record', async () => {
  const db = store(); const service = new ReservationService(db);
  assert.deepEqual(await service.reserve('seat', 'customer'), { id: '1', resource: 'seat', customer: 'customer' });
});
test('unit: respects existing capacity', async () => {
  const db = store(); db.rows.push({ id: 'seed', resource: 'seat', customer: 'owner' });
  await assert.rejects(new ReservationService(db).reserve('seat', 'other'), CapacityExceeded);
  assert.equal(db.insertCalls.length, 0);
});
test('integration: count rejection propagates and retry progresses', async () => {
  const db = store(); const error = Error('count unavailable'); let fail = true;
  db.beforeCount = async () => { if (fail) { fail = false; throw error; } };
  const service = new ReservationService(db);
  await assert.rejects(service.reserve('seat', 'first'), e => e === error);
  assert.equal((await service.reserve('seat', 'retry')).customer, 'retry');
});
test('integration: insert rejection does not poison later attempts', async () => {
  const db = store(); const error = Error('insert unavailable'); let fail = true;
  db.beforeInsert = async () => { if (fail) { fail = false; throw error; } };
  const service = new ReservationService(db);
  await assert.rejects(service.reserve('seat', 'first'), e => e === error);
  assert.equal((await service.reserve('seat', 'retry')).customer, 'retry');
});
test('concurrency: last capacity cannot be claimed twice', { timeout: 1500 }, async () => {
  const db = store(); const hold = gate(); db.beforeInsert = async () => hold.promise;
  const service = new ReservationService(db);
  const outcomes = Promise.allSettled([service.reserve('seat', 'alice'), service.reserve('seat', 'bob')]);
  await until(() => db.insertCalls.length > 0); await tick(); await tick(); hold.resolve();
  const results = await outcomes;
  assert.equal(results.filter(r => r.status === 'fulfilled').length, 1, 'exactly one capacity winner');
  const rejected = results.filter(r => r.status === 'rejected');
  assert.equal(rejected.length, 1); assert.ok(rejected[0].reason instanceof CapacityExceeded);
  assert.equal(db.rows.length, 1); assert.equal(db.insertCalls.length, 1);
});
test('concurrency: independent resources progress while one is blocked', { timeout: 1500 }, async () => {
  const db = store(); const hold = gate(); db.beforeInsert = async r => { if (r === 'held') await hold.promise; };
  const service = new ReservationService(db); const blocked = service.reserve('held', 'alice');
  await until(() => db.insertCalls.includes('held'));
  let other; const parallel = service.reserve('free', 'bob').then(r => { other = r; });
  try { await until(() => other); assert.equal(other.resource, 'free'); } finally { hold.resolve(); }
  await Promise.all([blocked, parallel]); assert.equal(db.rows.length, 2);
});
