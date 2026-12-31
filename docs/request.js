'use strict';

const board = 'https://github.com/TomFairMind/one-for-all/issues/new';
const strings = {
  en: {
    title: 'Ask for help · One for All',
    heading: 'What would make your day easier?',
    intro: "Ask in any language. Volunteers use spare AI time to help for free. A reply isn't guaranteed. Our board requires a GitHub account. You can also copy your draft.",
    step1: '1 / 2 · Your question', example: 'Try an example', clear: 'Clear example',
    goal: 'What do you need help with?', goalHint: 'A weekly planner for my parents',
    problem: 'Where are you stuck?', optional: 'Optional', problemHint: 'I only have a phone. Most templates use tiny text.',
    result: 'What would a good result look like?', resultHint: 'One printable A4 page with large text',
    privacy: 'This is a public request. Leave out names, contact details, addresses, passwords and private links.',
    preview: 'Preview my request', local: 'Your draft stays here until you choose where to share it.',
    step2: '2 / 2 · Preview', edit: 'Edit', summary: 'Nothing has been posted. Check the text below.',
    agree: 'I welcome AI-assisted answers and understand that this request will be public.',
    github: 'Continue to GitHub', confirm: 'Copy first in case sign-in clears your draft. Press Create to post publicly with your GitHub username. Read replies there.',
    demo: 'Example only. Edit it to ask your own question.', elsewhere: 'Or use our public board', copy: 'Copy request', share: 'Share…',
    shareHint: 'Share it once where AI help is welcome. Volunteers may miss posts outside GitHub.',
    board: 'Public requests', about: 'About One for All', marker: 'AI-assisted help welcome. #OneForAllHelp',
    problemLead: 'Where I got stuck', resultLead: 'What would help',
    missing: 'Please fill in this field.', unsafe: 'Please remove links, contact details, account mentions or private codes.',
    copied: 'Copied. Paste it into a post and publish it yourself. Nothing has been sent yet.',
    manual: 'Select and copy the preview above. Nothing has been sent.',
    shareDone: 'Check the app you chose to see whether the post went through.',
    long: 'Copy first, then open GitHub and paste your text into the description. Start the title with [Help].',
    next: 'Ask another question', copyTitle: 'Copy title', copyBody: 'Copy description',
    retry: 'I did not post. Reopen my draft', digits: 'This looks like a phone number. Remove contact details before sharing.',
    open: 'Open a blank GitHub issue', opened: 'Finish in GitHub. If you posted already, check your issue before trying again.'
  },
  zh: {
    title: '发起求助 · One for All',
    heading: '想请人帮个忙？', intro: '用你熟悉的语言说说困难。志愿者会用闲置的 AI 额度免费帮忙，无法保证每条都有回复。公开求助板需要 GitHub 账号，也可以只复制草稿。',
    step1: '1 / 2 · 写下问题', example: '试填示例', clear: '清空示例',
    goal: '你想做什么？', goalHint: '给爸妈做一张每周计划表',
    problem: '现在卡在哪里？', optional: '选填', problemHint: '我只有手机，找到的模板字都太小。',
    result: '希望拿到什么样的结果？', resultHint: '字大一些，一张 A4 纸就能打印出来。',
    privacy: '这是公开求助。请别填写姓名、联系方式、住址、密码或私人链接。',
    preview: '预览求助内容', local: '选择分享方式前，草稿只留在本页。',
    step2: '2 / 2 · 预览', edit: '返回修改', summary: '尚未发布，请先检查下面的内容。',
    agree: '我欢迎 AI 协助解答，也知道发布后所有人都能看到这条求助。',
    github: '前往 GitHub 确认发布', confirm: '建议先复制，以免登录后草稿丢失。点 Create 后求助和 GitHub 用户名都会公开，回到原帖看回复。',
    demo: '这是试填示例。请返回修改为自己的问题。', elsewhere: '或发布到公益求助区', copy: '复制求助文案', share: '分享…',
    shareHint: '选一个允许 AI 帮助的社区发布一次即可。志愿者不一定能搜到站外帖子。',
    board: '查看公开求助', about: '关于 One for All', marker: '欢迎 AI 协助解答。#OneForAllHelp',
    problemLead: '遇到的困难', resultLead: '希望得到的结果',
    missing: '请填写这一项。', unsafe: '请先移除链接、联系方式、账号或私人代码。',
    copied: '已复制，尚未发送。请到你选择的社区粘贴并发布。',
    manual: '请选中上方文案自行复制。尚未发送。',
    shareDone: '请到你选择的应用确认是否发布成功。',
    long: '内容较长，请先复制，再打开 GitHub 粘贴到正文，标题请以 [Help] 开头。',
    next: '另问一题', copyTitle: '复制标题', copyBody: '复制正文',
    retry: '我还没发布，重新打开草稿', digits: '这串数字像电话号码，请移除联系方式。',
    open: '打开 GitHub 空白求助帖', opened: '请在 GitHub 完成发布。如果已经发过，请先核对原帖，以免重复。'
  }
};
const fields = ['goal', 'problem', 'result'];
const clean = value => value.trim().replace(/\s+/gu, ' ');
function validate(values) {
  for (const key of fields) {
    const value = clean(values[key]).normalize('NFKC');
    if (!value && key !== 'problem') return [key, 'missing'];
    const checked = value.replace(/\[@[\p{L}_][\p{L}\p{N}_ ]{0,48}\]/gu, '#');
    if (/@|https?:|www\.|(?:password|passcode|api[_ -]?key|密码|验证码)\s*(?:[:=：]|是|\bis\b|\d)|[\u202A-\u202E\u2066-\u2069]/iu.test(checked)) {
      return [key, 'unsafe'];
    }
    // Allow calendar dates, without relaxing the check for eight-digit phone numbers.
    const numbers = value.replace(/(^|[^\d+.\-])((?:19|20)\d{2})-((?:19|20)\d{2})(?![\d.\-])/gu,
      (whole, prefix, year, next) => Number(next) === Number(year) + 1 ? prefix + '#' : whole)
      .replace(/(^|[^\d+.-])((?:19|20)\d{2}-\d{2}-\d{2})(?![\d.-])/gu,
      (whole, prefix, date) => {
        const parsed = new Date(date + 'T00:00:00Z');
        return Number.isFinite(parsed.getTime()) && parsed.toISOString().startsWith(date)
          ? prefix + '#' : whole;
      });
    if (/(?:\d[\s().+-]*){8,}/u.test(numbers)) return [key, 'digits'];
  }
}
function requestId() {
  const bytes = crypto.getRandomValues(new Uint8Array(6));
  return 'OFA-' + Array.from(bytes, b => b.toString(16).padStart(2,'0')).join('').toUpperCase();
}
function compose(values, lang, consent, ref) {
  const s = strings[lang];
  const title = '[Help] ' + clean(values.goal);
  const line = (label, text) => label + (lang === 'zh' ? '：' : ' — ') + clean(text);
  const body = [clean(values.problem) && line(s.problemLead, values.problem),
    line(s.resultLead, values.result), ref, consent && s.marker].filter(Boolean).join('\n\n');
  const text = title + '\n\n' + body;
  const url = new URL(board);
  url.searchParams.set('title', title);
  url.searchParams.set('body', body);
  const long = url.href.length > 1900;
  return {title, body, text, long, href: consent && !validate(values) ? (long ? board : url.href) : null};
}

function start() {
  const el = id => document.getElementById(id);
  const pref = new URLSearchParams(location.search).get('lang') || navigator.language;
  let lang = /^zh/i.test(pref) ? 'zh' : 'en';
  let sample = false;
  let ref = requestId();
  let opened = false;
  const values = () => Object.fromEntries(fields.map(id => [id, el(id).value]));
  const current = () => compose(values(), lang, !sample && el('consent').checked, ref);
  function resetErrors() {
    el('validation').hidden = true;
    for (const key of fields) el(key).removeAttribute('aria-invalid');
  }
  function updateActions() {
    const view = current();
    el('draft').textContent = view.text;
    el('demo').hidden = !sample;
    el('consent').disabled = sample;
    for (const key of ['copy', 'share', 'github']) el(key).disabled = !view.href || (key === 'github' && opened);
    el('github').querySelector('span').textContent = strings[lang][view.long ? 'open' : 'github'];
    el('confirm').textContent = strings[lang][view.long ? 'long' : 'confirm'];
    el('longCopy').hidden = !view.long || !view.href;
    el('next').hidden = !opened && !view.href;
    el('retry').hidden = !opened || !view.href;
    el('status').textContent = opened ? strings[lang].opened : '';
  }
  function updateExample() {
    el('sample').hidden = !sample && fields.some(key => el(key).value.length);
    el('sample').textContent = strings[lang][sample ? 'clear' : 'example'];
  }
  function translate(next) {
    lang = next;
    const s = strings[lang];
    document.documentElement.lang = lang === 'en' ? 'en' : 'zh-Hans';
    document.title = s.title;
    document.querySelectorAll('[data-t]').forEach(node => node.textContent = s[node.dataset.t]);
    document.querySelectorAll('[data-ph]').forEach(node => node.placeholder = s[node.dataset.ph]);
    for (const key of ['en','zh']) el(key).setAttribute('aria-pressed', String(key === lang));
    if (sample) for (const key of fields) el(key).value = s[key+'Hint'];
    el('consent').checked = false;
    updateActions();
    updateExample();
    resetErrors();
  }
  for (const key of ['en','zh']) el(key).onclick = () => translate(key);
  el('sample').onclick = () => {
    if (!sample && fields.some(key => el(key).value)) return;
    sample = !sample;
    for (const key of fields) el(key).value = sample ? strings[lang][key+'Hint'] : '';
    resetErrors();
    updateExample();
  };
  el('write').oninput = () => {
    sample = false;
    opened = false;
    el('consent').checked = false;
    resetErrors();
    updateExample();
  };
  el('write').onsubmit = event => {
    event.preventDefault();
    resetErrors();
    const error = validate(values());
    if (error) {
      const [key, message] = error;
      el('validation').hidden = false;
      el('validation').textContent = strings[lang][message];
      el(key).setAttribute('aria-invalid','true');
      el(key).focus();
      return;
    }
    el('write').hidden = true;
    el('review').hidden = false;
    document.body.classList.add('reviewing');
    el('consent').checked = false;
    updateActions();
    el('preview-title').focus({preventScroll:true});
    window.scrollTo(0,0);
  };
  el('back').onclick = () => {
    el('review').hidden = true;
    el('write').hidden = false;
    el('consent').checked = false;
    document.body.classList.remove('reviewing');
    el('goal').focus({preventScroll:true});
    window.scrollTo(0,0);
  };
  el('consent').onchange = updateActions;
  el('github').onclick = () => {
    const view = current();
    if (!view.href || opened) return;
    opened = true;
    updateActions();
    window.open(view.href, '_blank', 'noopener,noreferrer');
  };
  el('retry').onclick = () => {
    if (!opened || !current().href) return;
    opened = false;
    el('github').onclick();
  };
  el('next').onclick = () => {
    if (!current().href && !opened) return;
    ref = requestId();
    opened = false;
    sample = false;
    for (const key of fields) el(key).value = '';
    el('back').click();
    resetErrors();
    updateExample();
    updateActions();
  };
  async function copyPart(part) {
    if (!current().href) return;
    try {
      await navigator.clipboard.writeText(current()[part]);
      el('status').textContent = strings[lang].copied;
    } catch {
      const view = current();
      const range = document.createRange();
      range.selectNodeContents(el('draft'));
      if (part !== 'text') {
        const start = part === 'title' ? 0 : view.title.length + 2;
        range.setStart(el('draft').firstChild, start);
        range.setEnd(el('draft').firstChild, start + view[part].length);
      }
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      el('status').textContent = strings[lang].manual;
    }
  };
  el('copy').onclick = () => copyPart('text');
  el('copyTitle').onclick = () => copyPart('title');
  el('copyBody').onclick = () => copyPart('body');
  el('share').hidden = typeof navigator.share !== 'function';
  el('share').onclick = async () => {
    if (!current().href) return;
    try {
      await navigator.share({text: current().text});
      el('status').textContent = strings[lang].shareDone;
    } catch (error) {
      if (error.name !== 'AbortError') el('status').textContent = strings[lang].manual;
    }
  };
  translate(lang);
  el('write').hidden = false;
}
if (typeof document !== 'undefined') start();
if (typeof module !== 'undefined') module.exports = {compose, validate, strings, requestId};
