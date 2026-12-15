// Build a local, self-contained editable example with just Node.
const { readFileSync, writeFileSync, mkdirSync } = require('node:fs');
const { join } = require('node:path');
const skill = join(__dirname, '../.agents/skills/ppt-design-engineer');
const read = name => readFileSync(join(skill, name), 'utf8');

function example() {
  const editor = read('assets/deck-editor.js');
  const stage = read('assets/deck-stage.js');
  if (/<\/script/i.test(editor + stage)) throw Error('Review inline scripts');
  return readFileSync(join(__dirname, 'fixtures/editor/index.html'), 'utf8')
    .replace('<!-- LICENSE -->', () => '<!--\n' + read('LICENSE') + '-->')
    .replace('/* EDITOR */', () => editor)
    .replace('/* STAGE */', () => stage);
}
module.exports = example;
if (require.main === module) {
  const dir = join(__dirname, '../output');
  mkdirSync(dir, { recursive: true });
  const path = join(dir, 'rain.edit.html');
  writeFileSync(path, example());
  console.log(path);
}
