// 临时验证脚本：语法、240 步零拒绝、报警抓捕/逃狱与好感度分档故事
const fs = require('fs');
const vm = require('vm');
const html = fs.readFileSync('D:/过日子游戏设计/第一周/捣蛋鬼角色包_v2.6.html', 'utf8');
const code = html.match(/<script>([\s\S]*?)<\/script>/)[1];

const noop = () => {};
function mkEl(id) {
  const el = {
    id, value: '', textContent: '', innerHTML: '', style: {}, dataset: {},
    classList: { add: noop, remove: noop, toggle: noop, contains: () => false },
    selectedOptions: [{ textContent: '2x 标准' }],
    appendChild: noop, removeChild: noop, setAttribute: noop, addEventListener: noop,
    getContext: () => new Proxy({
      canvas: { width: 1920, height: 1080 },
      measureText: t => ({ width: String(t).length * 10 }),
      createLinearGradient: () => ({ addColorStop: noop }),
      createRadialGradient: () => ({ addColorStop: noop }),
      getImageData: () => ({ data: new Uint8ClampedArray(4) }),
    }, { get: (t, k) => (k in t ? t[k] : noop) }),
    getBoundingClientRect: () => ({ left: 0, top: 0, width: 1920, height: 1080 }),
    querySelectorAll: () => [], querySelector: () => mkEl('q'),
    focus: noop, blur: noop, click: noop, scrollIntoView: noop,
  };
  return el;
}
const els = {};
const document = {
  getElementById: id => (els[id] || (els[id] = mkEl(id))),
  querySelectorAll: () => [], querySelector: () => mkEl('q'),
  createElement: tag => mkEl(tag), addEventListener: noop, body: mkEl('body'),
  documentElement: mkEl('html'), hidden: false, title: '',
};
const ctx = {
  document, console, Math, Date, JSON, Object, Array, String, Number, Boolean,
  window: null, navigator: { userAgent: 'node' },
  setInterval: () => 1, clearInterval: noop, setTimeout: () => 1, clearTimeout: noop,
  requestAnimationFrame: () => 1, cancelAnimationFrame: noop,
  localStorage: { getItem: () => null, setItem: noop, removeItem: noop },
  alert: noop, confirm: () => true, prompt: () => '',
  URL: { createObjectURL: () => 'blob:x', revokeObjectURL: noop },
  Blob: function(){}, Image: function(){},
  devicePixelRatio: 1, innerWidth: 1920, innerHeight: 1080,
  addEventListener: noop, removeEventListener: noop,
};
ctx.window = ctx;
vm.createContext(ctx);
vm.runInContext(code, ctx, { filename: 'rolepack.js' });

const { ENGINE, TROUBLEMAKER, buildRolePackage, AFFINITY_STORIES, advanceOneStep } =
  vm.runInContext('({ENGINE,TROUBLEMAKER,buildRolePackage,AFFINITY_STORIES,advanceOneStep})', ctx);
let rejects = 0;
const oldLog = ENGINE.log.bind(ENGINE);
ENGINE.log = (...args) => { if (String(args[0]).includes('【引擎拒绝】')) rejects++; return oldLog(...args); };

let arrests = 0, escapes = 0;
for (let i = 0; i < 240; i++) {
  advanceOneStep();
  if (TROUBLEMAKER.in_jail) arrests++;
  if (TROUBLEMAKER.jailbreak_count > escapes) escapes = TROUBLEMAKER.jailbreak_count;
}
const pkg = buildRolePackage();
const tests = [
  ['240 步零引擎拒绝', rejects === 0],
  ['好感度分档故事 4 档', Object.keys(AFFINITY_STORIES).length === 4],
  ['每档 2 句故事对话', Object.values(AFFINITY_STORIES).every(v => v.length === 2)],
  ['报警抓捕方法存在', typeof TROUBLEMAKER.rollArrest === 'function'],
  ['抓捕与逃狱计数存在', 'arrest_count' in pkg.status && 'jailbreak_count' in pkg.status],
  ['导出含分档故事目录', pkg.affinity_story_dialogue.player_tiers.length === 4 && pkg.affinity_story_dialogue.player_tiers[3].story.length === 2],
  ['导出含报警逃狱说明', pkg.arrest_and_jailbreak && pkg.arrest_and_jailbreak.escape.includes('翻窗逃狱')],
  ['导出含 police/jailbreak 动作', pkg.interaction_hooks.emits.includes('police') && pkg.interaction_hooks.emits.includes('jailbreak')],
  ['四季与小吃街保留', pkg.seasons.catalog.length === 4 && pkg.food_street.stall_count === 14],
  ['弹窗逻辑保留', pkg.dialogue_ui.mode === 'non_blocking_bottom_dock'],
  ['240 步内至少发生一次抓捕', pkg.status.arrest_count > 0],
  ['240 步内至少发生一次逃狱', pkg.status.jailbreak_count > 0],
];
let fail = 0;
for (const [name, ok] of tests) { console.log((ok ? 'PASS ' : 'FAIL ') + name); if (!ok) fail++; }
console.log('---', 'arrests=', pkg.status.arrest_count, 'jailbreaks=', pkg.status.jailbreak_count, 'rejects=', rejects, 'fail=', fail);
process.exit(fail ? 1 : 0);
