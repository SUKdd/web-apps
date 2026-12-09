/* 纯逻辑层：抽题、判分、速查检索（与网页版 quiz.html 同一套算法） */
import { QUESTIONS } from './questions.js';

export const BANK = QUESTIONS;
export const LETTERS = ['A', 'B', 'C', 'D', 'E'];

/* 归一化：全角转半角 → 小写 → 只留汉字/字母/数字 */
function toHalfWidth(s) {
	return String(s || '').replace(/[\uFF01-\uFF5E]/g, function (c) {
		return String.fromCharCode(c.charCodeAt(0) - 0xFEE0);
	}).replace(/\u3000/g, ' ');
}
export function normText(s) {
	var t = toHalfWidth(s).toLowerCase();
	return t.replace(/[^\u4e00-\u9fa5a-z0-9]/g, '');
}
function bigrams(s) {
	var out = [];
	for (var i = 0; i < s.length - 1; i++) out.push(s.substr(i, 2));
	return out;
}

/* 建索引：bigram 倒排，避免每次全量线性扫 */
BANK.forEach(function (it) {
	it._n = normText(it.q);
	it._bgs = Array.from(new Set(bigrams(it._n)));
	it._bgn = it._bgs.length;
});
var IDX = new Map();
BANK.forEach(function (it, i) {
	it._bgs.forEach(function (b) {
		var arr = IDX.get(b);
		if (!arr) { arr = []; IDX.set(b, arr); }
		arr.push(i);
	});
});

function lev(a, b) {
	if (a === b) return 0;
	var la = a.length, lb = b.length;
	if (la === 0) return lb;
	if (lb === 0) return la;
	var prev = new Array(lb + 1), cur = new Array(lb + 1), j;
	for (j = 0; j <= lb; j++) prev[j] = j;
	for (var i = 1; i <= la; i++) {
		cur[0] = i;
		var ca = a.charCodeAt(i - 1);
		for (j = 1; j <= lb; j++) {
			var cost = (ca === b.charCodeAt(j - 1)) ? 0 : 1;
			var m = prev[j - 1] + cost;
			if (prev[j] + 1 < m) m = prev[j] + 1;
			if (cur[j - 1] + 1 < m) m = cur[j - 1] + 1;
			cur[j] = m;
		}
		var tmp = prev; prev = cur; cur = tmp;
	}
	return prev[lb];
}
function levSim(a, b) {
	var m = Math.max(a.length, b.length);
	if (!m) return 1;
	return 1 - lev(a, b) / m;
}

/* 速查：返回 {results:[{i, s}], ms, ntok, best} */
export function lookup(raw, topN) {
	topN = topN || 3;
	var now = (typeof performance !== 'undefined') ? function () { return performance.now(); }
		: function () { return Date.now(); };
	var t0 = now();
	var tokens = String(raw || '').split(/[\s,，、;；|/]+/).map(normText).filter(function (x) { return x.length > 0; });
	if (!tokens.length) return { results: [], ms: 0, ntok: 0, best: 0 };
	var totalW = 0;
	var cand = new Map();
	tokens.forEach(function (tk) {
		var w = Math.min(tk.length, 6);
		totalW += w;
		if (tk.length < 2) {
			for (var i = 0; i < BANK.length; i++) {
				if (BANK[i]._n.indexOf(tk) >= 0) {
					var c0 = cand.get(i) || { sum: 0 };
					c0.sum += 0.4 * w; cand.set(i, c0);
				}
			}
			return;
		}
		var tb = Array.from(new Set(bigrams(tk)));
		var cnt = new Map();
		tb.forEach(function (b) {
			var l = IDX.get(b);
			if (l) for (var k = 0; k < l.length; k++) {
				var idx = l[k];
				cnt.set(idx, (cnt.get(idx) || 0) + 1);
			}
		});
		cnt.forEach(function (hit, idx) {
			var recall = hit / tb.length;
			var dice = (2 * hit) / (tb.length + BANK[idx]._bgn);
			var ts = 0.5 * recall + 0.5 * dice;
			var c = cand.get(idx) || { sum: 0 };
			c.sum += ts * w;
			cand.set(idx, c);
		});
	});
	var arr = [];
	cand.forEach(function (c, i) { arr.push({ i: i, s: c.sum / totalW }); });
	arr.sort(function (a, b) { return b.s - a.s; });
	var top = arr.slice(0, 20);
	var qn = normText(String(raw || ''));
	if (qn.length >= 6) {
		top.forEach(function (o) {
			var sim = levSim(qn, BANK[o.i]._n);
			var blended = 0.6 * o.s + 0.4 * sim;
			if (blended > o.s) o.s = blended;
		});
	}
	top.sort(function (a, b) { return b.s - a.s; });
	var out = top.filter(function (o) { return o.s >= 0.30; }).slice(0, topN);
	var best = top.length ? top[0].s : 0;
	return { results: out, ms: now() - t0, ntok: tokens.length, best: best };
}

/* 抽题 / 判分 */
var _rng = Math.random;
export function setRNG(f) { _rng = f; }
function shuffleIn(a) {
	for (var i = a.length - 1; i > 0; i--) {
		var j = Math.floor(_rng() * (i + 1));
		var t = a[i]; a[i] = a[j]; a[j] = t;
	}
	return a;
}
export function buildExam(n) {
	var ids = [];
	for (var i = 0; i < BANK.length; i++) ids.push(i);
	shuffleIn(ids);
	return ids.slice(0, Math.min(n || 50, ids.length));
}
export function isCorrect(it, sel) {
	return String(sel || '') === it.a;
}
export function gradeExam(ids, sels) {
	var right = 0, wrong = [];
	for (var i = 0; i < ids.length; i++) {
		if (isCorrect(BANK[ids[i]], sels[i])) right++;
		else wrong.push(i);
	}
	var percent = ids.length ? Math.round(right / ids.length * 100) : 0;
	return { right: right, total: ids.length, percent: percent, wrongIds: wrong };
}

/* 展示辅助 */
export function ansTextOf(it) {
	return String(it.a || '').split('').map(function (c) {
		var k = LETTERS.indexOf(c);
		return it.o[k] ? c + '、' + it.o[k] : c;
	}).join(' ／ ');
}
export const TYPE_TOTAL = {
	'单选': BANK.filter(function (x) { return x.t === '单选'; }).length,
	'多选': BANK.filter(function (x) { return x.t === '多选'; }).length,
	'判断': BANK.filter(function (x) { return x.t === '判断'; }).length,
	'total': BANK.length
};
