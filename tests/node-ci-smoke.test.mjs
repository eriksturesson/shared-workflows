import { test } from 'node:test';
import assert from 'node:assert/strict';

test('Node smoke fixture runs', () => {
  assert.ok(Number(process.versions.node.split('.')[0]) >= 24);
  assert.equal(2 + 2, 4);
});
