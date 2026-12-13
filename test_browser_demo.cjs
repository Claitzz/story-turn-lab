const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { spawnSync } = require("node:child_process");
const vm = require("node:vm");

const root = __dirname;
const html = fs.readFileSync(path.join(root, "docs/index.html"), "utf8");
const n = () => ({
  value: "", listeners: {}, attributes: {},
  setAttribute(key, value) { this.attributes[key] = value; },
  addEventListener(key, handler) { this.listeners[key] = handler; },
  replaceChildren(...items) { this.items = items; }
});
const fields = Object.fromEntries(
  ["fixtures", "verdict", "timing", "findings", "trace", "custom-form", "custom-trace", "load-example"]
    .map(id => [id, n()])
);
const buttons = ["clean", "bad", "explicit_yes"].map(id => Object.assign(n(), { dataset: {case: id} }));
fields.fixtures.textContent = html.match(/<script id="fixtures" type="application\/json">([^<]+)<\/script>/)[1];
const document = {getElementById: id => fields[id], querySelectorAll: () => buttons, createElement: n};
const ctx = vm.createContext({document});
vm.runInContext(html.match(/<script id="demo">([\s\S]+)<\/script>/)[1], ctx);
const check = text => {
  fields["custom-trace"].value = text;
  fields["custom-form"].listeners.submit({preventDefault(){}});
  return fields.verdict.textContent;
};
const clean = JSON.parse(fs.readFileSync(path.join(root, "examples/ferry_clean.json"), "utf8"));

for (const [i, button] of buttons.entries()) {
  button.listeners.click();
  assert.equal(button.attributes["aria-pressed"], "true");
  const cli = spawnSync(process.env.PYTHON || "python3", ["story_turn_lab.py", `examples/ferry_${button.dataset.case}.json`], {cwd: root, encoding:"utf8"});
  assert.equal(cli.status, i === 1 ? 1 : 0, cli.stderr);
  assert.match(fields.verdict.textContent, cli.status === 1 ? /^Fail/ : /^Pass/);
}
assert.match(check(JSON.stringify(clean)), /^Pass/);
assert.match(check(JSON.stringify({...clean,result:{...clean.result,end:33}})), /^Fail/);
assert.match(fields.timing.textContent, /Expected stop: 35.*33/);
for (const bad of ["{", '{"version":1,"version":1}', JSON.stringify({...clean,extra:true}),
  JSON.stringify({...clean,choices:[{...clean.choices[0],tick:8}]}),
  JSON.stringify({...clean,start:Number.MAX_SAFE_INTEGER+1}), " ".repeat(65537)]) {
  assert.match(check(bad), /^Invalid input/);
  assert.equal(fields.timing.textContent,"");
  assert.equal(fields.findings.items.length,0);
}
fields["load-example"].listeners.click();
assert.deepEqual(JSON.parse(fields["custom-trace"].value),clean);
assert.match(fields.verdict.textContent, /^Pass/);
assert.match(fields.timing.textContent, /Expected stop: 35.*35/);
assert.equal(fields.findings.items.length,0);
const max = Number.MAX_SAFE_INTEGER;
const edge = {...clean,start:max,skip_to:max,choices:[],result:{...clean.result,end:max}};
assert.match(check(JSON.stringify(edge)), /^Pass/);
assert.match(check(JSON.stringify({...edge,start:max+1})), /9007199254740991/);
console.log("Demo: three presets match the Python CLI; custom pass/fail, invalid input, tick bounds and immediate reset pass.");
