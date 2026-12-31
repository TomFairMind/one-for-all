// Offline, using built-in Node modules. No post is ever submitted.
const test = require('node:test');
const assert = require('node:assert/strict');
const {compose, validate} = require('../docs/request.js');
const form = {goal:'One page & a logo + 🧡', problem:'Only a phone', result:'A4'};
const board = 'https://github.com/TomFairMind/one-for-all/issues/new';

test('unchecked preview has neither a submission URL nor an AI consent line', () => {
  const preview = compose(form, 'en', false);
  assert.equal(preview.href,null);
  assert(!preview.text.includes('#OneForAllHelp'));
});
test('newlines, Unicode and query characters stay inside the two GitHub fields', () => {
  const request = compose({...form, problem:'A&B ?\nlabels=other#issue'}, 'en', true);
  const u = new URL(request.href);
  assert.equal(u.origin+u.pathname,board);
  assert.deepEqual([...u.searchParams.keys()],['title','body']);
  assert.equal(u.searchParams.get('title'),'[Help] '+form.goal);
  assert(u.searchParams.get('body').includes('A&B ? labels=other#issue'));
  assert(u.searchParams.get('body').endsWith('AI-assisted help welcome. #OneForAllHelp'));
});
test('Chinese can omit the middle field', () => {
  const request = compose({goal:'周计划',problem:'',result:'大字版'},'zh',true);
  assert(!request.text.includes('遇到的困难'));
  assert(request.text.endsWith('欢迎 AI 协助解答。#OneForAllHelp'));
});
test('long text can be copied completely without sending an oversized URL', () => {
  const result = '字'.repeat(170);
  const request = compose({...form, problem:'测'.repeat(230), result},'zh',true);
  assert.equal(request.href,board);
  assert(request.text.includes(result));
});
test('reject empty goals, contact details and pasted links before handoff', () => {
  for (const text of ['  ', 'me@example.com', '＋６４ ２１ １２３ ４５６７', 'https://example.net',
                     'www.example.com', '密码：do-not-send', '@mention']) {
    assert(validate({...form,goal:text}));
    assert.equal(compose({...form,goal:text},'en',true).href,null);
  }
  assert.equal(validate(form),undefined);
});
test('one draft carries the same code in both languages and both destinations', () => {
  const ref = require('../docs/request.js').requestId();
  assert.match(ref,/^OFA-[0-9A-F]{12}$/);
  for (const locale of ['en','zh']) {
    const draft = compose(form,locale,true,ref);
    assert(draft.text.includes(ref));
    assert(new URL(draft.href).searchParams.get('body').includes(ref));
  }
});

test('allow real ISO dates and keep contact details blocked', () => {
  for (const goal of ['2027-01-01 起的周计划','Plan for 2028-02-29']) {
    assert.equal(validate({...form,goal}),undefined);
  }
  for (const goal of ['2027-02-29','02123456','+2027-01-01','2027-01-01 02123456','２０２７０１０１','+64 21 123 4567']) {
    assert.equal(compose({...form,goal},'zh',true).href,null);
  }
});

test('allow typical planning and table examples without opening a contact bypass', () => {
  for (const goal of ['2026-2027学年校历','SUM([@数量])']) assert.equal(validate({...form,goal}),undefined);
  for (const goal of ['密码是123456','2026-2027 021 555 0123','[@user] contact@example.com','[@my.name]','2026-2028-01-02']) {
    assert.equal(compose({...form,goal},'zh',true).href,null);
  }
});
