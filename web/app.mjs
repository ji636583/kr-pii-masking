import { labels, maskDocument } from './masking.mjs';

const form = document.querySelector('.input-panel');
const source = document.querySelector('#source-text');
const result = document.querySelector('#masked-document');
const status = document.querySelector('#result-status');
const submit = form.querySelector('button[type="submit"]');
const loadExample = document.querySelector('#load-example');
const clearInput = document.querySelector('#clear-input');
const sourceLength = document.querySelector('#source-length');
const typeOptions = document.querySelector('#type-options');
const maskFormat = document.querySelector('#mask-format');
const copyResult = document.querySelector('#copy-result');
const downloadResult = document.querySelector('#download-result');
const outputFeedback = document.querySelector('#output-feedback');
const numberFormat = new Intl.NumberFormat('ko-KR');

let maskedText = null;

const example = `프로젝트 제안요청서 (합성 예시)

사업명: 도서 대출 시스템 개선
담당자: 가람샘
연락처: 010-0000-0000
테스트 식별번호: 000000-3000000

요청 내용: 대출 현황 조회 및 월별 통계 화면 구축`;

function selectedTypes() {
  return Array.from(typeOptions.querySelectorAll('input:checked'), (option) => option.value);
}

function updateOutput(text) {
  maskedText = text;
  copyResult.disabled = text === null;
  downloadResult.disabled = text === null;
  outputFeedback.textContent = '';
}

function renderMasking() {
  const types = selectedTypes();
  const { segments, counts } = maskDocument(source.value, { types, format: maskFormat.value });
  updateOutput(segments.map((segment) => segment.text).join(''));
  const total = Object.values(counts).reduce((sum, count) => sum + count, 0);

  result.replaceChildren(...segments.map(({ text, type }) => {
    if (!type) return document.createTextNode(text);

    const tag = document.createElement('mark');
    tag.textContent = text;
    return tag;
  }));

  const breakdown = types
    .map((type) => `${labels[type]} ${counts[type]}건`)
    .join(' · ');

  status.textContent = total
    ? `총 ${total}건 · ${breakdown}`
    : '규칙이 찾은 항목이 없습니다.';
}

function updateEditor() {
  const length = source.value.length;
  sourceLength.textContent = numberFormat.format(length) + ' / ' + numberFormat.format(source.maxLength);
  clearInput.disabled = length === 0;
}

function resetPreview() {
  updateEditor();
  updateOutput(null);
  const hasText = source.value.trim().length > 0;
  const hasTypes = selectedTypes().length > 0;
  const placeholder = document.createElement('p');
  placeholder.className = 'empty-state';
  if (!hasText) {
    placeholder.textContent = '문서를 입력하면 마스킹할 수 있습니다.';
  } else if (!hasTypes) {
    placeholder.textContent = '마스킹할 항목을 하나 이상 선택하세요.';
  } else {
    placeholder.textContent = '마스킹을 실행하면 결과가 여기에 표시됩니다.';
  }

  result.replaceChildren(placeholder);
  status.textContent = '실행 전';
  submit.disabled = !hasText || !hasTypes;
}

function showExample() {
  source.value = example;
  resetPreview();
  if (!submit.disabled) renderMasking();
}

source.addEventListener('input', resetPreview);
typeOptions.addEventListener('change', resetPreview);
typeOptions.disabled = false;
maskFormat.addEventListener('change', resetPreview);
maskFormat.disabled = false;
loadExample.addEventListener('click', showExample);
clearInput.addEventListener('click', () => {
  source.value = '';
  resetPreview();
  source.focus();
});
copyResult.addEventListener('click', async () => {
  const text = maskedText;
  if (text === null) return;
  let feedback;
  try {
    await navigator.clipboard.writeText(text);
    feedback = '결과를 복사했습니다.';
  } catch {
    feedback = '복사할 수 없습니다. 결과를 선택해 직접 복사하세요.';
  }
  if (maskedText === text) outputFeedback.textContent = feedback;
});
downloadResult.addEventListener('click', () => {
  if (maskedText === null) return;

  const url = URL.createObjectURL(new Blob([maskedText], { type: 'text/plain;charset=utf-8' }));
  const link = document.createElement('a');
  link.href = url;
  link.download = 'masked-document.txt';
  link.hidden = true;
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  outputFeedback.textContent = '텍스트 파일 다운로드를 요청했습니다.';
});
loadExample.disabled = false;

if (source.value) {
  resetPreview();
} else {
  showExample();
}

form.addEventListener('submit', (event) => {
  event.preventDefault();
  renderMasking();
});
