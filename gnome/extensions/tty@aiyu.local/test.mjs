// node gnome/extensions/tty@aiyu.local/test.mjs
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {columns, formatRate, parseShortcuts, pickDirectional, shortAppName} from './util.js';

assert.equal(shortAppName('Google Chrome'), 'chrome');
assert.equal(shortAppName('Visual Studio Code'), 'code');
assert.equal(shortAppName(null), '?');
assert.equal(formatRate(2048), '0.00');
assert.equal(formatRate(20 * 1024), '0.02');
assert.equal(formatRate(3.5 * 1024 * 1024), '3.50');

const cur = {x: 500, y: 500};
const left = {x: 100, y: 500}, right = {x: 900, y: 520}, farRightAbove = {x: 700, y: 100};
assert.equal(pickDirectional(cur, [left, right, farRightAbove], 1), right);
assert.equal(pickDirectional(cur, [left, right], -1), left);
assert.equal(pickDirectional(cur, [left], 1), null);

const cols = columns({x: 1920, y: 32, width: 1001, height: 1048}, [1, 1, 1]);
assert.deepEqual(cols.map(c => [c.x, c.width]), [[1920, 333], [2253, 333], [2586, 335]]);
assert.ok(cols.every(c => c.y === 32 && c.height === 1048));
assert.deepEqual(columns({x: 0, y: 0, width: 800, height: 600}, [1]), [{x: 0, y: 0, width: 800, height: 600}]);
const wide = columns({x: 0, y: 0, width: 1000, height: 10}, [2, 1, 1]);
assert.deepEqual(wide.map(c => [c.x, c.width]), [[0, 500], [500, 250], [750, 250]]);
assert.deepEqual(columns({x: 0, y: 0, width: 100, height: 10}, []), []);

const md = readFileSync(new URL('../../../shortcut.md', import.meta.url), 'utf8');
const sections = parseShortcuts(md);
assert.ok(sections.length >= 5);
assert.deepEqual(sections[0].rows[0], ['Super+Return', 'Terminal (GNOME Terminal)']);
assert.ok(sections.every(s => s.rows.every(([k, a]) => k && a && !k.includes('---'))));
console.log('tty tests ok');
