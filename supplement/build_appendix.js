// Builds the supplementary material (.docx) from the section markup files.
// Usage: node build_appendix.js  -> Ostowar_Supplementary_Material.docx
const fs = require('fs');
const path = require('path');
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, BorderStyle, AlignmentType,
  VerticalAlign, ImageRun, Footer, PageNumber, HeadingLevel, ShadingType, PageBreak,
} = require('docx');

const DIR = __dirname;
const FONT = 'Times New Roman';
const MONO = 'Courier New';
const BODY = 24, SMALL = 20, CODE = 17;
const TEXT_W = 11906 - 2 * 1440; // A4 width minus 1-inch margins (twips)
const NONE = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' };
const LINE = { style: BorderStyle.SINGLE, size: 8, color: '000000' };

const SECTIONS = [
  'S0_overview.md', 'S1_general_methods.md', 'S2_materials.md', 'S3_valence.md', 'S4_scalability.md',
  'S5_persistence.md', 'S6_generalization.md', 'S7_runs_prereg_deviations.md', 'S8_table4_notes.md', 'S9_references.md',
];

// inline: **bold**, *italic*, [[CHECK: ...]] highlighted, ^x superscript letter
function inline(text, base = {}) {
  const out = [];
  const re = /(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|\[\[[^\]]*\]\]|\^[a-z](?![a-z]))/g;
  let last = 0, m;
  const push = (s, o = {}) => { if (s) out.push(new TextRun({ text: s, font: FONT, size: BODY, ...base, ...o })); };
  while ((m = re.exec(text))) {
    push(text.slice(last, m.index));
    const tok = m[0];
    if (tok.startsWith('**')) push(tok.slice(2, -2), { bold: true });
    else if (tok.startsWith('[[')) push(tok, { highlight: 'yellow' });
    else if (tok.startsWith('^')) push(tok.slice(1), { superScript: true });
    else push(tok.slice(1, -1), { italics: true });
    last = m.index + tok.length;
  }
  push(text.slice(last));
  return out;
}
const para = (children, o = {}) => new Paragraph({ spacing: { before: 0, after: 120, line: 276 }, ...o, children });

function pngSize(file) {
  const b = fs.readFileSync(file);
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
}

function splitRow(line) {
  let s = line.trim();
  if (s.startsWith('|')) s = s.slice(1);
  if (s.endsWith('|')) s = s.slice(0, -1);
  return s.split(/(?<!\\)\|/).map(c => c.trim().replace(/\\\|/g, '|'));
}

function tableBlock(num, title, rows, note) {
  const out = [];
  out.push(para([new TextRun({ text: `Table ${num}`, bold: true, font: FONT, size: BODY })], { spacing: { before: 240, after: 60, line: 240 }, keepNext: true }));
  out.push(para([new TextRun({ text: title, italics: true, font: FONT, size: BODY })], { spacing: { before: 0, after: 120, line: 240 }, keepNext: true }));
  const header = rows[0], body = rows.slice(1);
  const n = header.length;
  const cells = body.flat();
  const avg = cells.reduce((a, c) => a + c.length, 0) / Math.max(cells.length, 1);
  if (n >= 4 && avg > 90) {
    // dense table: render each row as a record (heading from column 1, then labelled fields)
    body.forEach((r, ri) => {
      out.push(new Paragraph({ keepNext: true, spacing: { before: ri === 0 ? 0 : 160, after: 40, line: 240 },
        border: { top: { style: BorderStyle.SINGLE, size: ri === 0 ? 8 : 2, color: ri === 0 ? '000000' : 'BBBBBB', space: 4 } },
        children: inline(r[0] || '', { size: SMALL, bold: true }) }));
      for (let i = 1; i < n; i++) {
        if (!r[i]) continue;
        out.push(new Paragraph({ spacing: { before: 0, after: 30, line: 240 }, indent: { left: 240 }, keepLines: true,
          children: [new TextRun({ text: header[i] + ': ', italics: true, font: FONT, size: SMALL }), ...inline(r[i], { size: SMALL })] }));
      }
    });
    out.push(new Paragraph({ spacing: { before: 60, after: 0 }, border: { top: LINE }, children: [] }));
    if (note) out.push(para([new TextRun({ text: 'Note. ', italics: true, font: FONT, size: SMALL }), ...inline(note, { size: SMALL })], { spacing: { before: 80, after: 240, line: 240 } }));
    else out.push(para([], { spacing: { before: 0, after: 200 } }));
    return out;
  }
  // widths proportional to longest word-wrapped content (sqrt-damped), min share
  const len = Array.from({ length: n }, (_, i) => Math.max(...rows.map(r => (r[i] || '').length), 4));
  const wts = len.map(l => Math.sqrt(Math.min(l, 120)));
  const sum = wts.reduce((a, b) => a + b, 0);
  const wordMin = Array.from({ length: n }, (_, i) => Math.max(...rows.map(r => Math.max(...String(r[i] || '').split(/\s+/).map(w => w.length), 0))));
  let widths = wts.map((w, i) => Math.max(Math.round(TEXT_W * w / sum), 900, Math.min(wordMin[i] * 110 + 250, 2200)));
  const scale = TEXT_W / widths.reduce((a, b) => a + b, 0);
  widths = widths.map(w => Math.round(w * scale));
  const mk = (txt, w, { top = false, bottom = false } = {}) => new TableCell({
    width: { size: w, type: WidthType.DXA },
    borders: { top: top ? LINE : NONE, bottom: bottom ? LINE : NONE, left: NONE, right: NONE },
    margins: { top: 30, bottom: 30, left: 70, right: 70 },
    verticalAlign: VerticalAlign.TOP,
    children: [new Paragraph({ spacing: { before: 0, after: 0, line: 240 }, children: inline(txt, { size: SMALL }) })],
  });
  const trs = [new TableRow({ tableHeader: true, children: header.map((h, i) => mk(h, widths[i], { top: true, bottom: true })) })];
  body.forEach((r, ri) => {
    const last = ri === body.length - 1;
    trs.push(new TableRow({ cantSplit: true, children: Array.from({ length: n }, (_, i) => mk(r[i] || '', widths[i], { bottom: last })) }));
  });
  out.push(new Table({
    width: { size: TEXT_W, type: WidthType.DXA }, columnWidths: widths,
    borders: { top: NONE, bottom: NONE, left: NONE, right: NONE, insideHorizontal: NONE, insideVertical: NONE }, rows: trs,
  }));
  if (note) out.push(para([new TextRun({ text: 'Note. ', italics: true, font: FONT, size: SMALL }), ...inline(note, { size: SMALL })], { spacing: { before: 80, after: 240, line: 240 } }));
  else out.push(para([], { spacing: { before: 0, after: 200 } }));
  return out;
}

function figureBlock(num, file, caption) {
  const abs = path.isAbsolute(file) ? file : path.join(DIR, file);
  const out = [];
  out.push(para([new TextRun({ text: `Figure ${num}`, bold: true, font: FONT, size: BODY })], { spacing: { before: 240, after: 60, line: 240 }, keepNext: true }));
  out.push(para([new TextRun({ text: caption.split('. ')[0].replace(/\.$/, ''), italics: true, font: FONT, size: BODY })], { spacing: { before: 0, after: 120, line: 240 }, keepNext: true }));
  if (fs.existsSync(abs)) {
    const { w, h } = pngSize(abs);
    const maxW = 600, maxH = 760;
    let W = maxW, H = Math.round(h * maxW / w);
    if (H > maxH) { H = maxH; W = Math.round(w * maxH / h); }
    out.push(new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 0, after: 80 },
      children: [new ImageRun({ type: 'png', data: fs.readFileSync(abs), transformation: { width: W, height: H } })] }));
  } else {
    out.push(para(inline(`[[CHECK: missing figure file ${file}]]`)));
  }
  const rest = caption.includes('. ') ? caption.slice(caption.indexOf('. ') + 2) : '';
  if (rest) out.push(para([new TextRun({ text: 'Note. ', italics: true, font: FONT, size: SMALL }), ...inline(rest, { size: SMALL })], { spacing: { before: 0, after: 240, line: 240 } }));
  return out;
}

function parse(md) {
  const L = md.replace(/\r/g, '').split('\n');
  const out = [];
  const toc = [];
  let i = 0, buf = [], inRefs = false;
  const flush = () => {
    if (buf.length) {
      out.push(inRefs ? para(inline(buf.join(' ').trim()), { indent: { left: 720, hanging: 720 } }) : para(inline(buf.join(' ').trim())));
      buf = [];
    }
  };
  while (i < L.length) {
    const line = L[i];
    if (line.startsWith('```')) {
      flush();
      const code = [];
      i++;
      while (i < L.length && !L[i].startsWith('```')) code.push(L[i++]);
      i++;
      code.forEach((c, k) => out.push(new Paragraph({
        spacing: { before: k === 0 ? 60 : 0, after: k === code.length - 1 ? 160 : 0, line: 220 },
        shading: { type: ShadingType.CLEAR, color: 'auto', fill: 'F3F3F3' },
        children: [new TextRun({ text: c.length ? c : ' ', font: MONO, size: CODE })],
      })));
      continue;
    }
    let m;
    if ((m = line.match(/^(#{1,3})\s+(.*)$/))) {
      flush();
      const lvl = m[1].length, txt = m[2].trim();
      if (lvl === 1) inRefs = /^References$/.test(txt);
      if (lvl === 1) toc.push(txt);
      const size = lvl === 1 ? 28 : lvl === 2 ? 24 : 24;
      out.push(new Paragraph({
        heading: lvl === 1 ? HeadingLevel.HEADING_1 : lvl === 2 ? HeadingLevel.HEADING_2 : HeadingLevel.HEADING_3,
        pageBreakBefore: lvl === 1, keepNext: true,
        alignment: lvl === 1 ? AlignmentType.CENTER : AlignmentType.LEFT,
        spacing: { before: lvl === 1 ? 0 : 240, after: 120, line: 240 },
        children: [new TextRun({ text: txt, bold: true, italics: lvl === 3, font: FONT, size, color: '000000' })],
      }));
      i++; continue;
    }
    if ((m = line.match(/^TABLE\s+(\S+)\s*\|\s*(.*)$/))) {
      flush();
      i++;
      while (i < L.length && !L[i].trim()) i++;
      const rows = [];
      while (i < L.length && L[i].trim().startsWith('|')) {
        if (!/^\s*\|?\s*:?-{2,}/.test(L[i])) rows.push(splitRow(L[i]));
        i++;
      }
      while (i < L.length && !L[i].trim() && L[i + 1] && L[i + 1].startsWith('NOTE:')) i++;
      let note = null;
      if (i < L.length && L[i].startsWith('NOTE:')) { note = L[i].slice(5).trim(); i++; }
      out.push(...tableBlock(m[1], m[2].trim(), rows, note));
      continue;
    }
    if ((m = line.match(/^FIGURE\s+(\S+)\s*\|\s*([^|]+)\|\s*(.*)$/))) {
      flush();
      out.push(...figureBlock(m[1], m[2].trim(), m[3].trim()));
      i++; continue;
    }
    if ((m = line.match(/^(\s*)[-*]\s+(.*)$/))) {
      flush();
      out.push(new Paragraph({ spacing: { before: 0, after: 60, line: 276 }, indent: { left: 360 + 360 * Math.floor(m[1].length / 2), hanging: 240 },
        children: [new TextRun({ text: '•\t', font: FONT, size: BODY }), ...inline(m[2])] }));
      i++; continue;
    }
    if ((m = line.match(/^(\d+)\.\s+(.*)$/))) {
      flush();
      out.push(new Paragraph({ spacing: { before: 0, after: 60, line: 276 }, indent: { left: 360, hanging: 300 },
        children: [new TextRun({ text: `${m[1]}.\t`, font: FONT, size: BODY }), ...inline(m[2])] }));
      i++; continue;
    }
    if (!line.trim()) { flush(); i++; continue; }
    buf.push(line.trim());
    i++;
  }
  flush();
  return { out, toc };
}

const all = [], tocAll = [];
for (const f of SECTIONS) {
  const p = path.join(DIR, 'sections', f);
  if (!fs.existsSync(p)) { console.warn('missing', f); continue; }
  const { out, toc } = parse(fs.readFileSync(p, 'utf8'));
  all.push(...out); tocAll.push(...toc);
}

const meta = JSON.parse(fs.readFileSync(path.join(DIR, 'meta.json'), 'utf8'));
const front = [
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 2400, after: 240 }, children: [new TextRun({ text: 'Supplementary Material', bold: true, font: FONT, size: 32 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 0, after: 240 }, children: inline(meta.title, { size: 28 }) }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 0, after: 720 }, children: inline(meta.authors) }),
  para([new TextRun({ text: 'Contents', bold: true, font: FONT, size: BODY })], { spacing: { before: 240, after: 120 } }),
  ...tocAll.map(h => para(inline(h), { spacing: { before: 0, after: 60, line: 276 }, indent: { left: 360 } })),
];

const doc = new Document({
  styles: { default: { document: { run: { font: FONT, size: BODY } } } },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: SMALL })] })] }) },
    children: [...front, ...all],
  }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(path.join(DIR, 'Ostowar_Supplementary_Material.docx'), b); console.log('ok'); });
