// Check the data of each built guide before anyone opens it. Read only.
//
// 1. The page script must parse (a missing comma once made the whole Work Order map vanish).
// 2. Every box has every field the panel reads.
// 3. Every arrow, path and template names a real box or template.
// 4. No two boxes share a cell of the chart, and every box sits inside a phase band.
// 5. No long dash anywhere in the page (house rule).
//
// Run: node check.js
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const GUIDES = ['Installation_Flow_Guide.html', 'Inventory_Flow_Guide.html'];
const BOX_FIELDS = ['t', 'r', 'c', 's', 'title', 'who', 'sum', 'steps', 'man', 'tools', 'own', 'train', 'fail', 'exc'];
const KINDS = ['start', 'auto', 'human', 'form', 'decision', 'output', 'end'];
// the chart has 5 columns after the phase label column
const COLUMNS = 5;

function logicProblems(items, where) {
  const problems = [];
  for (const item of items) {
    if (typeof item === 'string') continue;
    if (item[0] === 's' && typeof item[1] === 'string') continue;
    if (item[0] !== 'if' || typeof item[1] !== 'string' || !Array.isArray(item[2])) {
      problems.push(`${where}: a logic item is not a step or an if`);
      continue;
    }
    for (const [label, branch] of item[2]) {
      if (typeof label !== 'string' || !Array.isArray(branch)) problems.push(`${where}: branch of "${item[1]}" is malformed`);
      else problems.push(...logicProblems(branch, where));
    }
  }
  return problems;
}

function check(file) {
  const page = fs.readFileSync(path.join(__dirname, '..', file), 'utf8');
  const problems = [];
  if (page.includes('—')) problems.push('the page holds a long dash');

  const script = page.split('<script>')[1].split('</script>')[0];
  new vm.Script(script);

  // the data sits between "const T=" and "const KIND=". Run only that part, with no browser.
  const data = script.slice(script.indexOf('const T='), script.indexOf('const KIND='));
  const { T, TN, N, PH, E, P, C, S } = vm.runInNewContext(`${data}; ({T, TN, N, PH, E, P, C, S})`);

  const shown = Object.entries(N).filter(([, box]) => !box.hide);
  const cells = {};
  for (const [id, box] of shown) {
    for (const field of BOX_FIELDS) if (box[field] === undefined) problems.push(`${id}: no "${field}"`);
    if (!KINDS.includes(box.t)) problems.push(`${id}: unknown kind "${box.t}"`);
    if (box.c < 1 || box.c + box.s - 1 > COLUMNS) problems.push(`${id}: outside the ${COLUMNS} columns`);
    if (!PH.some(([, , from, to]) => box.r >= from && box.r < to)) problems.push(`${id}: row ${box.r} is in no phase`);
    for (let column = box.c; column < box.c + box.s; column++) {
      const cell = `${box.r}:${column}`;
      if (cells[cell]) problems.push(`${id} and ${cells[cell]} share row ${box.r}, column ${column}`);
      cells[cell] = id;
    }
    for (const key of box.tpl || []) if (!T[key] || !TN[key]) problems.push(`${id}: template "${key}" is missing in T or TN`);
    for (const tool of box.tools || []) if (!['conn', 'hard', 'risk'].includes(tool[1])) problems.push(`${id}: tool status "${tool[1]}"`);
    for (const link of box.train || []) if (link === undefined) problems.push(`${id}: a training link is undefined`);
    if (box.logic) problems.push(...logicProblems(box.logic, id));
  }

  const ids = new Set(shown.map(([id]) => id));
  for (const [from, to] of E) if (!ids.has(from) || !ids.has(to)) problems.push(`arrow ${from} > ${to} names a missing box`);
  for (const route of P) for (const id of route.seq) if (!ids.has(id)) problems.push(`path "${route.n}" names a missing box: ${id}`);
  for (const [id] of shown) {
    const linked = E.some(([from, to]) => from === id || to === id);
    if (!linked) problems.push(`${id}: no arrow in or out`);
  }

  console.log(`${file}: ${shown.length} boxes, ${E.length} arrows, ${P.length} paths, ${C.length} conflicts, ${S.length} systems, ${problems.length} problems`);
  for (const problem of problems) console.log('  ! ' + problem);
  return problems.length;
}

const total = GUIDES.filter(file => fs.existsSync(path.join(__dirname, '..', file))).map(check).reduce((sum, count) => sum + count, 0);
process.exit(total ? 1 : 0);
