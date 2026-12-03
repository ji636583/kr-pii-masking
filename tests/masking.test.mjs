import assert from 'node:assert/strict';
import test from 'node:test';
import { maskDocument } from '../web/masking.mjs';

function render(input) {
  const { segments, counts } = maskDocument(input);
  return { text: segments.map((segment) => segment.text).join(''), counts };
}

test('preserves Unicode and line endings around tagged spans', () => {
  const { text, counts } = render('🙂 테스트\r\n  담당자명： 가람샘  \r\n연락처: 010-0000-0000\r\n코드: 000000-3000000');
  assert.equal(text, '🙂 테스트\r\n  담당자명： [PERSON_1]  \r\n연락처: [PHONE_1]\r\n코드: [RRN_1]');
  assert.deepEqual(counts, { PERSON: 1, PHONE: 1, RRN: 1 });
});

test('uses separate ordinals for each supported type', () => {
  const { text } = render('성명: 가람샘\n신청인: 나래\n전화 010.0000.0000 / 017 0000 0000');
  assert.equal(text, '성명: [PERSON_1]\n신청인: [PERSON_2]\n전화 [PHONE_1] / [PHONE_2]');
});

test('leaves long IDs and mixed number separators as plain text', () => {
  const input = '201000000000 / 010000000001 / 10000003000000 / 010-0000.0000\n이름 예시: 가람샘';
  assert.deepEqual(render(input), { text: input, counts: { PERSON: 0, PHONE: 0, RRN: 0 } });
});
