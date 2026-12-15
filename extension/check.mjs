import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

const source = readFileSync(new URL('index.js', import.meta.url), 'utf8');
const manifest = JSON.parse(readFileSync(new URL('extension.json', import.meta.url)));
let input = '[\r\nU1\r\nLQFP48\r\n]\r\n(\r\nDBG_TX\r\nU1-30\r\nJ1-1\r\n)\r\n';
const saved = [];
const errors = [];
const eda = {
  sch_ManufactureData: { async getNetlistFile(name, format) {
    assert.equal(format, 'Protel2');
    return new Blob([input]);
  } },
  sys_FileSystem: { async saveFile(blob, name) {
    assert.equal(name, 'migration-interfaces.json');
    saved.push(JSON.parse(await blob.text()));
  } },
  sys_Dialog: { showInformationMessage(message) { errors.push(message); } }
};
const exports = vm.runInNewContext(source + '\nedaEsbuildExportName', {eda, Blob});
const click = exports[manifest.headerMenus.sch[0].menuItems[0].registerFn];
await click();
assert.deepEqual(saved[0].nets, [{name:'DBG_TX', endpoints:['U1-30','J1-1']}]);
assert.equal(saved[0].sourceNetlist, input);
for (input of ['', '(\nDBG_TX\nU1-30']) await click();
assert.equal(errors.length, 2);
assert.equal(saved.length, 1);
console.log('PASS: menu callback, export, empty and truncated netlists');
