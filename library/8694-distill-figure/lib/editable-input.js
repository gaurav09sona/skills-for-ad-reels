// editable-input.js — "edit this and watch the figure change" pattern
// (generalized from text-as-graph.ts). Renders an inline text field (or a small
// set of fields) and calls back on every keystroke so a figure can recompute live.
//
//   editableText(d3, {
//     sel: '#fig', value: 'Graphs are all around us',
//     placeholder: 'Type a sentence…', onInput: (text) => rebuild(text),
//   });
//
// Also: tokenField — splits the input into word/char tokens and reports them,
// handy for text->graph style figures where each token becomes a node.

import { tokens } from './figure-kit.js';

export function editableText(d3, { sel, value = '', placeholder = '', onInput,
                                   fontSize = 22, width = '100%' } = {}) {
  const root = (typeof sel === 'string' ? d3.select(sel) : sel);
  const input = root.append('input').attr('type', 'text')
    .attr('placeholder', placeholder).property('value', value)
    .style('font-family', tokens.font).style('font-size', fontSize + 'px')
    .style('width', width).style('box-sizing', 'border-box')
    .style('padding', '6px 10px').style('color', tokens.ink)
    .style('border', `1px solid ${tokens.grid}`).style('border-radius', '8px')
    .style('background', '#fff').style('outline', 'none')
    .on('focus', function () { d3.select(this).style('border-color', tokens.blue); })
    .on('blur', function () { d3.select(this).style('border-color', tokens.grid); })
    .on('input', (e) => onInput && onInput(e.target.value));
  if (onInput) onInput(value);
  return input;
}

export function tokenize(text, mode = 'word') {
  if (mode === 'char') return [...text].map((t, i) => ({ token: t, i }));
  return text.split(/\s+/).filter(Boolean).map((t, i) => ({ token: t, i }));
}

export function tokenField(d3, { sel, value = '', mode = 'word', onTokens, ...rest } = {}) {
  return editableText(d3, {
    sel, value, ...rest,
    onInput: (text) => onTokens && onTokens(tokenize(text, mode), text),
  });
}
