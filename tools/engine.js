/* 麻雀エンジン: 画面に依存しないルール・点数計算・CPU */
var MJ = (function () {
  'use strict';
  var E = 27, HAKU = 31;
  function T(id) { return id >> 2; }
  function isRed(id) { return id === 16 || id === 52 || id === 88; }
  function isYao(t) { return t >= 27 || t % 9 === 0 || t % 9 === 8; }
  function zeros() { var a = new Array(34); for (var i = 0; i < 34; i++) a[i] = 0; return a; }
  function counts(ids) { var c = zeros(); for (var i = 0; i < ids.length; i++) c[ids[i] >> 2]++; return c; }

  /* ---------- 向聴数 ---------- */
  var memo = new Map();
  function suitTable(c, off, n) {
    var key = n === 7 ? 1 : 0, i;
    for (i = 0; i < n; i++) key = key * 5 + c[off + i];
    key = key * 2 + (n === 7 ? 1 : 0);
    var got = memo.get(key);
    if (got) return got;
    var a = []; for (i = 0; i < n; i++) a.push(c[off + i]);
    a.push(0, 0);
    var best = [-1, -1, -1, -1, -1, -1, -1, -1, -1, -1]; /* [頭*5+面子] = 搭子の最大 */
    (function dfs(i, m, t, h) {
      while (i < n && a[i] === 0) i++;
      if (i >= n) { var k = h * 5 + m; if (t > best[k]) best[k] = t; return; }
      if (m + t < 4) {
        if (a[i] >= 3) { a[i] -= 3; dfs(i, m + 1, t, h); a[i] += 3; }
        if (n === 9 && a[i + 1] && a[i + 2]) { a[i]--; a[i + 1]--; a[i + 2]--; dfs(i, m + 1, t, h); a[i]++; a[i + 1]++; a[i + 2]++; }
        if (a[i] >= 2) { a[i] -= 2; dfs(i, m, t + 1, h); a[i] += 2; }
        if (n === 9 && i < 8 && a[i + 1]) { a[i]--; a[i + 1]--; dfs(i, m, t + 1, h); a[i]++; a[i + 1]++; }
        if (n === 9 && i < 7 && a[i + 2]) { a[i]--; a[i + 2]--; dfs(i, m, t + 1, h); a[i]++; a[i + 2]++; }
      }
      if (!h && a[i] >= 2) { a[i] -= 2; dfs(i, m, t, 1); a[i] += 2; }
      dfs(i + 1, m, t, h);
    })(0, 0, 0, 0);
    if (memo.size > 60000) memo.clear();
    memo.set(key, best);
    return best;
  }
  function combine(x, y) {
    var r = [-1, -1, -1, -1, -1, -1, -1, -1, -1, -1];
    for (var h1 = 0; h1 < 2; h1++) for (var m1 = 0; m1 < 5; m1++) {
      var a = x[h1 * 5 + m1]; if (a < 0) continue;
      for (var h2 = 0; h1 + h2 < 2; h2++) for (var m2 = 0; m1 + m2 < 5; m2++) {
        var b = y[h2 * 5 + m2]; if (b < 0) continue;
        var k = (h1 + h2) * 5 + m1 + m2, v = a + b;
        if (v > r[k]) r[k] = v;
      }
    }
    return r;
  }
  function shantenNormal(c, melds) {
    var r = combine(combine(suitTable(c, 0, 9), suitTable(c, 9, 9)), combine(suitTable(c, 18, 9), suitTable(c, 27, 7)));
    var need = 4 - melds, best = 8;
    for (var h = 0; h < 2; h++) for (var m = 0; m <= need; m++) {
      var t = r[h * 5 + m]; if (t < 0) continue;
      var s = 8 - 2 * (melds + m) - Math.min(t, need - m) - h;
      if (s < best) best = s;
    }
    return best;
  }
  function shanten(c, melds) {
    var s = shantenNormal(c, melds);
    if (melds === 0) {
      var pairs = 0, kinds = 0, yk = 0, yp = 0;
      for (var i = 0; i < 34; i++) if (c[i]) {
        kinds++; if (c[i] >= 2) pairs++;
        if (isYao(i)) { yk++; if (c[i] >= 2) yp = 1; }
      }
      s = Math.min(s, 6 - pairs + Math.max(0, 7 - kinds), 13 - yk - yp);
    }
    return s;
  }
  /* own: 鳴いた分も含めて自分が持っている枚数。4枚使い切った牌は待ちに数えない */
  function waitsOf(c, melds, own) {
    var w = [];
    if (shanten(c, melds) !== 0) return w;
    for (var t = 0; t < 34; t++) if (c[t] < 4 && (!own || own[t] < 4)) {
      c[t]++; if (shanten(c, melds) === -1) w.push(t); c[t]--;
    }
    return w;
  }

  /* ---------- 役と点数 ---------- */
  function decompose(c) {
    var out = [], sets = [];
    function rec(i, pair) {
      while (i < 34 && c[i] === 0) i++;
      if (i >= 34) { out.push({ pair: pair, sets: sets.slice() }); return; }
      if (c[i] >= 3) { c[i] -= 3; sets.push({ k: 't', t: i }); rec(i, pair); sets.pop(); c[i] += 3; }
      if (i < 27 && i % 9 < 7 && c[i + 1] && c[i + 2]) {
        c[i]--; c[i + 1]--; c[i + 2]--; sets.push({ k: 'r', t: i }); rec(i, pair); sets.pop(); c[i]++; c[i + 1]++; c[i + 2]++;
      }
    }
    for (var j = 0; j < 34; j++) if (c[j] >= 2) { c[j] -= 2; rec(0, j); c[j] += 2; }
    return out;
  }
  var GREEN = { 19: 1, 20: 1, 21: 1, 23: 1, 25: 1, 32: 1 };
  var WN = ['東', '南', '西', '北'];

  function scoreOf(han, fu, yakuman, opts) {
    if (yakuman) return { base: 8000 * yakuman, label: yakuman > 1 ? yakuman + '倍役満' : '役満' };
    if (han >= 13) return { base: 8000, label: '数え役満' };
    if (han >= 11) return { base: 6000, label: '三倍満' };
    if (han >= 8) return { base: 4000, label: '倍満' };
    if (han >= 6) return { base: 3000, label: '跳満' };
    var b = fu * Math.pow(2, 2 + han);
    if (han >= 5 || b >= 2000 || (opts && opts.kiriage && b >= 1920)) return { base: 2000, label: '満貫' };
    return { base: b, label: '' };
  }

  /* x: c(手の内+和了牌), melds[{k:'chi|pon|minkan|kakan|ankan', t}], win, tsumo, ... */
  function evaluate(x) {
    var c = x.c, melds = x.melds, closed = melds.every(function (m) { return m.k === 'ankan'; });
    var all = c.slice(), i;
    melds.forEach(function (m) { if (m.k === 'chi') { all[m.t]++; all[m.t + 1]++; all[m.t + 2]++; } else all[m.t] += 3; });
    var suits = [0, 0, 0, 0], yao = 0, hon = 0, total = 0, green = true;
    for (i = 0; i < 34; i++) if (all[i]) {
      suits[i < 27 ? (i / 9) | 0 : 3] += all[i]; total += all[i];
      if (isYao(i)) yao += all[i];
      if (i >= 27) hon += all[i];
      if (!GREEN[i]) green = false;
    }
    var numSuits = (suits[0] ? 1 : 0) + (suits[1] ? 1 : 0) + (suits[2] ? 1 : 0);
    var common = [], ym0 = [];
    if (x.tenhou) ym0.push(['天和', 1]);
    if (x.chiihou) ym0.push(['地和', 1]);
    if (x.riichi === 2) common.push(['ダブル立直', 2]); else if (x.riichi) common.push(['立直', 1]);
    if (x.ippatsu) common.push(['一発', 1]);
    if (closed && x.tsumo) common.push(['門前清自摸和', 1]);
    if (x.haitei) common.push([x.tsumo ? '海底摸月' : '河底撈魚', 1]);
    if (x.rinshan) common.push(['嶺上開花', 1]);
    if (x.chankan) common.push(['槍槓', 1]);
    if (yao === 0 && (closed || x.opts.kuitan)) common.push(['断么九', 1]);
    if (numSuits === 1 && hon) common.push(['混一色', closed ? 3 : 2]);
    if (numSuits === 1 && !hon) common.push(['清一色', closed ? 6 : 5]);
    if (yao === total && hon && numSuits) common.push(['混老頭', 2]);
    if (hon === total) ym0.push(['字一色', 1]);
    if (yao === total && !hon) ym0.push(['清老頭', 1]);
    if (green) ym0.push(['緑一色', 1]);

    var best = null;
    function consider(yaku, ym, fu) {
      var r;
      if (ym.length) {
        var n = 0; ym.forEach(function (y) { n += y[1]; });
        r = { yaku: ym, han: 0, fu: fu, yakuman: n };
      } else {
        if (!yaku.length) return;
        var h = 0; yaku = yaku.slice();
        if (x.dora) yaku.push(['ドラ', x.dora]);
        if (x.aka) yaku.push(['赤ドラ', x.aka]);
        if (x.ura) yaku.push(['裏ドラ', x.ura]);
        yaku.forEach(function (y) { h += y[1]; });
        r = { yaku: yaku, han: h, fu: fu, yakuman: 0 };
      }
      var s = scoreOf(r.han, r.fu, r.yakuman, x.opts);
      r.base = s.base; r.label = s.label;
      if (!best || r.base > best.base || (r.base === best.base && (r.han > best.han || (r.han === best.han && r.fu > best.fu)))) best = r;
    }

    if (!melds.length) {
      var kinds = 0, pairs = 0, yk = 0;
      for (i = 0; i < 34; i++) if (c[i]) { kinds++; if (c[i] === 2) pairs++; if (isYao(i)) yk++; }
      if (yk === 13 && kinds === 13) consider([], ym0.concat([['国士無双', 1]]), 0);
      if (pairs === 7) consider([['七対子', 2]].concat(common), ym0, 25);
    }
    decompose(c.slice()).forEach(function (d) {
      if (d.sets.length + melds.length !== 4) return;
      var spots = [];
      if (d.pair === x.win) spots.push(-1);
      d.sets.forEach(function (s, k) {
        if (s.k === 't' ? s.t === x.win : (x.win >= s.t && x.win <= s.t + 2 && x.win < 27)) spots.push(k);
      });
      spots.forEach(function (sp) {
        var yaku = common.slice(), ym = ym0.slice();
        var runs = [], trips = [], ankou = 0, kans = 0, fu = 20, wait2 = false, ryan = false;
        d.sets.forEach(function (s, k) {
          if (s.k === 'r') {
            runs.push(s.t);
            if (k === sp) {
              var o = x.win - s.t, p = s.t % 9;
              if (o === 1 || (o === 0 && p === 6) || (o === 2 && p === 0)) wait2 = true; else ryan = true;
            }
          } else {
            trips.push(s.t);
            var open = k === sp && !x.tsumo;
            if (!open) ankou++;
            fu += (open ? 2 : 4) * (isYao(s.t) ? 2 : 1);
          }
        });
        if (sp === -1) wait2 = true;
        melds.forEach(function (m) {
          if (m.k === 'chi') { runs.push(m.t); return; }
          trips.push(m.t);
          var f = 2;
          if (m.k === 'ankan') { ankou++; kans++; f = 16; } else if (m.k !== 'pon') { kans++; f = 8; }
          fu += f * (isYao(m.t) ? 2 : 1);
        });
        var pairYaku = 0;
        if (d.pair >= HAKU) pairYaku = 2;
        if (d.pair === x.round) pairYaku += 2;
        if (d.pair === x.seat) pairYaku += 2;
        fu += pairYaku; if (wait2) fu += 2;
        var pinfu = !melds.length && runs.length === 4 && !pairYaku && ryan;
        if (pinfu) { yaku.push(['平和', 1]); fu = x.tsumo ? 20 : 30; }
        else {
          if (x.tsumo) fu += 2; else if (closed) fu += 10;
          fu = Math.ceil(fu / 10) * 10;
          if (fu < 30) fu = 30;
        }
        function has(a, v) { return a.indexOf(v) >= 0; }
        var dr = 0, wd = 0;
        trips.forEach(function (t) {
          if (t >= HAKU) { dr++; yaku.push(['役牌 ' + '白發中'[t - HAKU], 1]); }
          else if (t >= E) {
            wd++;
            if (t === x.round) yaku.push(['場風 ' + WN[t - E], 1]);
            if (t === x.seat) yaku.push(['自風 ' + WN[t - E], 1]);
          }
        });
        if (closed) {
          var rc = {}, pe = 0;
          runs.forEach(function (r) { rc[r] = (rc[r] || 0) + 1; });
          Object.keys(rc).forEach(function (k) { pe += rc[k] >> 1; });
          if (pe === 2) yaku.push(['二盃口', 3]); else if (pe === 1) yaku.push(['一盃口', 1]);
        }
        for (i = 0; i < 7; i++) if (has(runs, i) && has(runs, i + 9) && has(runs, i + 18)) { yaku.push(['三色同順', closed ? 2 : 1]); break; }
        for (i = 0; i < 9; i++) if (has(trips, i) && has(trips, i + 9) && has(trips, i + 18)) { yaku.push(['三色同刻', 2]); break; }
        for (i = 0; i < 27; i += 9) if (has(runs, i) && has(runs, i + 3) && has(runs, i + 6)) { yaku.push(['一気通貫', closed ? 2 : 1]); break; }
        if (runs.length) {
          var cha = isYao(d.pair) && trips.every(isYao) && runs.every(function (r) { return r % 9 === 0 || r % 9 === 6; });
          if (cha) yaku.push(hon ? ['混全帯么九', closed ? 2 : 1] : ['純全帯么九', closed ? 3 : 2]);
        }
        if (trips.length === 4) yaku.push(['対々和', 2]);
        if (ankou === 3) yaku.push(['三暗刻', 2]);
        if (kans === 3) yaku.push(['三槓子', 2]);
        if (dr === 2 && d.pair >= HAKU) yaku.push(['小三元', 2]);
        if (ankou === 4) ym.push(['四暗刻', 1]);
        if (kans === 4) ym.push(['四槓子', 1]);
        if (dr === 3) ym.push(['大三元', 1]);
        if (wd === 4) ym.push(['大四喜', 1]);
        if (wd === 3 && d.pair >= E && d.pair < HAKU) ym.push(['小四喜', 1]);
        if (!melds.length && numSuits === 1 && !hon) {
          var o2 = suits[0] ? 0 : suits[1] ? 9 : 18, ok = c[o2] >= 3 && c[o2 + 8] >= 3;
          for (i = 1; i < 8; i++) if (!c[o2 + i]) ok = false;
          if (ok) ym.push(['九蓮宝燈', 1]);
        }
        consider(yaku, ym, fu);
      });
    });
    return best;
  }

  /* ---------- 対局の進行 ---------- */
  var DEFAULTS = {
    length: 'east', level: 1, kuitan: true, red: false, ippatsu: true, tobi: true, doubleRon: true,
    tenpaiRenchan: true, abort: true, extend: false, kiriage: false, nagashi: true
  };
  function merge(a, b) { var o = {}, k; for (k in a) o[k] = a[k]; for (k in b) o[k] = b[k]; return o; }

  function newGame(opts) {
    var G = {
      v: 1, opts: merge(DEFAULTS, opts || {}), scores: [25000, 25000, 25000, 25000],
      first: Math.floor(Math.random() * 4), round: 0, kyoku: 0, honba: 0, sticks: 0,
      noCall: false, auto: false, phase: 'start'
    };
    deal(G);
    return G;
  }
  function deal(G) {
    var w = [], i, j, t;
    for (i = 0; i < 136; i++) w.push(i);
    for (i = 135; i > 0; i--) { j = Math.floor(Math.random() * (i + 1)); t = w[i]; w[i] = w[j]; w[j] = t; }
    G.wall = w; G.pos = 0; G.kans = 0;
    G.dealer = (G.first + G.kyoku) % 4;
    G.P = [];
    for (i = 0; i < 4; i++) {
      G.P.push({ hand: w.slice(G.pos, G.pos + 13), drawn: -1, melds: [], river: [], riichi: 0, ippatsu: false, temp: false, perm: false, waits: [], safe: [], plan: '' });
      G.pos += 13;
    }
    G.P.forEach(function (p) { sortHand(p); setWaits(p); });
    G.turn = G.dealer; G.anyCall = false; G.rinshan = false; G.ban = []; G.last = null; G.pending = -1;
    G.ask = null; G.result = null; G.ev = { k: 'deal' }; G.phase = 'draw';
  }
  function sortHand(p) { p.hand.sort(function (a, b) { return a - b; }); }
  function setWaits(p) { p.waits = waitsOf(counts(p.hand), p.melds.length, counts(tilesAll(p))); }
  function remaining(G) { return 122 - G.pos - G.kans; }
  function seatWind(G, p) { return E + (p - G.dealer + 4) % 4; }
  function doraNext(t) {
    if (t < 27) return t % 9 === 8 ? t - 8 : t + 1;
    if (t < 31) return t === 30 ? 27 : t + 1;
    return t === 33 ? 31 : t + 1;
  }
  function indicators(G) { var a = []; for (var i = 0; i <= G.kans; i++) a.push(G.wall[126 + i * 2]); return a; }
  function uraIndicators(G) { var a = []; for (var i = 0; i <= G.kans; i++) a.push(G.wall[127 + i * 2]); return a; }
  function isClosed(p) { return p.melds.every(function (m) { return m.k === 'ankan'; }); }
  function tilesAll(p) { var a = p.hand.slice(); p.melds.forEach(function (m) { a = a.concat(m.ids); }); return a; }
  function countDora(ids, inds) {
    var n = 0;
    inds.forEach(function (d) { var t = doraNext(T(d)); ids.forEach(function (i) { if (T(i) === t) n++; }); });
    return n;
  }
  function judge(G, q, id, tsumo, chankan) {
    var p = G.P[q], ids = p.hand.concat([id]), c = counts(ids);
    if (shanten(c, p.melds.length) !== -1) return null;
    var all = tilesAll(p).concat([id]), first = !p.river.length && !G.anyCall;
    return evaluate({
      c: c, melds: p.melds, win: T(id), tsumo: tsumo, riichi: p.riichi, ippatsu: p.ippatsu && G.opts.ippatsu,
      haitei: remaining(G) === 0 && !chankan && !(tsumo && G.rinshan), rinshan: tsumo && G.rinshan, chankan: !!chankan,
      tenhou: tsumo && first && q === G.dealer, chiihou: tsumo && first && q !== G.dealer,
      round: E + G.round, seat: seatWind(G, q), opts: G.opts,
      dora: countDora(all, indicators(G)), ura: p.riichi && G.opts.ippatsu ? countDora(all, uraIndicators(G)) : 0,
      aka: G.opts.red ? all.filter(isRed).length : 0
    });
  }
  function furiten(p) {
    if (p.temp || p.perm) return true;
    return p.river.some(function (r) { return p.waits.indexOf(T(r.id)) >= 0; });
  }

  function acts(G) {
    var q = G.turn, p = G.P[q], a = { tsumo: false, riichi: [], ankan: [], kakan: [], kyushu: false, discards: [] };
    if (p.drawn < 0) {
      a.discards = p.hand.filter(function (i) { return G.ban.indexOf(T(i)) < 0; });
      if (!a.discards.length) a.discards = p.hand.slice();
      return a;
    }
    var ids = p.hand.concat([p.drawn]), c = counts(ids), rem = remaining(G), t, own = counts(tilesAll(p).concat([p.drawn]));
    a.tsumo = !!judge(G, q, p.drawn, true);
    if (rem > 0 && G.kans < 4) {
      for (t = 0; t < 34; t++) if (c[t] === 4) {
        if (!p.riichi) a.ankan.push(t);
        else if (t === T(p.drawn)) {
          var c2 = c.slice(); c2[t] = 0;
          if (waitsOf(c2, p.melds.length + 1, own).join() === p.waits.join()) a.ankan.push(t);
        }
      }
      if (!p.riichi) p.melds.forEach(function (m) { if (m.k === 'pon') ids.forEach(function (i) { if (T(i) === m.t) a.kakan.push(i); }); });
    }
    if (p.riichi) { a.discards = [p.drawn]; return a; }
    a.discards = ids;
    if (isClosed(p) && G.scores[q] >= 1000 && rem >= 4 && shanten(c, p.melds.length) <= 0) {
      for (t = 0; t < 34; t++) if (c[t]) {
        c[t]--;
        if (waitsOf(c, p.melds.length, own).length) ids.forEach(function (i) { if (T(i) === t) a.riichi.push(i); });
        c[t]++;
      }
    }
    if (G.opts.abort && !p.river.length && !G.anyCall) {
      var n = 0; for (t = 0; t < 34; t++) if (c[t] && isYao(t)) n++;
      a.kyushu = n >= 9;
    }
    return a;
  }

  function needHuman(G) {
    if (G.auto) return false;
    if (G.phase === 'claim') return !!G.ask;
    if (G.phase === 'act' && G.turn === 0) {
      if (!G.P[0].riichi) return true;
      var a = acts(G); return a.tsumo || a.ankan.length > 0;
    }
    return false;
  }

  function claimOptions(G, q) {
    var L = G.last, p = G.P[q], t = T(L.id), o = { ron: false, pon: [], chi: [], kan: false };
    if (p.waits.indexOf(t) >= 0 && !furiten(p) && judge(G, q, L.id, false, L.chankan)) o.ron = true;
    if (!L.chankan && !p.riichi && remaining(G) > 0) {
      var same = p.hand.filter(function (i) { return T(i) === t; });
      if (same.length >= 2) {
        var plain = same.filter(function (i) { return !isRed(i); }), red = same.filter(isRed);
        if (!G.opts.red) o.pon.push(same.slice(0, 2)); /* 赤ドラなしなら五はどれも同じ */
        else {
          if (plain.length >= 2) o.pon.push(plain.slice(0, 2));
          if (red.length) o.pon.push([red[0], plain[0]]);
        }
      }
      if (same.length === 3 && G.kans < 4) o.kan = true;
      if ((L.from + 1) % 4 === q && t < 27) {
        [[-2, -1], [-1, 1], [1, 2]].forEach(function (d) {
          var a = t + d[0], b = t + d[1], s = (t / 9) | 0;
          if (a < 0 || b > 26 || ((a / 9) | 0) !== s || ((b / 9) | 0) !== s) return;
          var A = pick(p, a, G), B = pick(p, b, G);
          A.forEach(function (i) { B.forEach(function (j) {
            /* 鳴いた後に捨てられる牌が残るか(喰い替え禁止) */
            var ban = banFor('chi', t, [i, j]);
            if (p.hand.some(function (k) { return k !== i && k !== j && ban.indexOf(T(k)) < 0; })) o.chi.push([i, j]);
          }); });
        });
      }
      o.pon = o.pon.filter(function (u) { return p.hand.some(function (k) { return u.indexOf(k) < 0 && T(k) !== t; }); });
    }
    o.any = o.ron || o.kan || o.pon.length > 0 || o.chi.length > 0;
    return o;
  }
  function pick(p, t, G) { /* 赤と普通の牌があるときだけ選択肢を分ける */
    var s = p.hand.filter(function (i) { return T(i) === t; });
    if (!s.length) return [];
    var n = s.filter(function (i) { return !isRed(i); }), r = s.filter(isRed), out = [];
    if (!G.opts.red) return [s[0]];
    if (n.length) out.push(n[0]);
    if (r.length) out.push(r[0]);
    return out;
  }
  function banFor(k, t, use) {
    var b = [t];
    if (k === 'chi') {
      var a = use.map(T).sort(function (x, y) { return x - y; });
      if (a[0] === t + 1 && t % 9 < 6) b.push(t + 3);
      if (a[1] === t - 1 && t % 9 > 2) b.push(t - 3);
    }
    return b;
  }

  function openClaim(G) {
    G.phase = 'claim'; G.ask = null; G.answer = null;
    if (G.auto || G.last.from === 0) return;
    var o = claimOptions(G, 0);
    if (G.noCall) { o.pon = []; o.chi = []; o.kan = false; o.any = o.ron; }
    if (o.any) G.ask = o;
  }

  function act(G, a) {
    var q = G.turn, p = G.P[q];
    if (a.k === 'tsumo') return finish(G, [q], -1, p.drawn, true);
    if (a.k === 'kyushu') return abortHand(G, '九種九牌');
    if (a.k === 'discard' || a.k === 'riichi') {
      var tg = a.id === p.drawn;
      if (!tg) { p.hand.splice(p.hand.indexOf(a.id), 1); if (p.drawn >= 0) p.hand.push(p.drawn); sortHand(p); }
      p.drawn = -1; p.ippatsu = false; p.temp = false; G.ban = []; G.rinshan = false;
      if (a.k === 'riichi') { p.riichi = !p.river.length && !G.anyCall ? 2 : 1; p.ippatsu = true; G.pending = q; }
      p.river.push({ id: a.id, r: a.k === 'riichi', tg: tg, c: false });
      setWaits(p);
      G.P.forEach(function (o) { if (o.riichi) o.safe.push(T(a.id)); });
      G.last = { id: a.id, from: q };
      G.ev = { k: a.k, p: q, id: a.id };
      return openClaim(G);
    }
    if (a.k === 'ankan') {
      var all = p.hand.concat([p.drawn]);
      var four = all.filter(function (i) { return T(i) === a.t; });
      p.hand = all.filter(function (i) { return T(i) !== a.t; }); p.drawn = -1; sortHand(p);
      p.melds.push({ k: 'ankan', t: a.t, ids: four, from: q });
      G.ev = { k: 'kan', p: q };
      return kanDraw(G, q);
    }
    if (a.k === 'kakan') {
      var m = p.melds.filter(function (m) { return m.k === 'pon' && m.t === T(a.id); })[0];
      if (a.id !== p.drawn) { p.hand.splice(p.hand.indexOf(a.id), 1); p.hand.push(p.drawn); sortHand(p); }
      p.drawn = -1; m.k = 'kakan'; m.ids.push(a.id);
      G.last = { id: a.id, from: q, chankan: true };
      G.ev = { k: 'kan', p: q };
      return openClaim(G);
    }
    throw new Error('bad act ' + a.k);
  }
  function kanDraw(G, q) {
    G.kans++; G.anyCall = true; G.P.forEach(function (p) { p.ippatsu = false; });
    var p = G.P[q]; setWaits(p);
    p.drawn = G.wall[121 + G.kans]; G.rinshan = true; G.turn = q; G.phase = 'act'; G.ban = [];
  }

  function answer(G, a) { G.answer = a; G.ask = null; }

  function resolve(G) {
    var L = G.last, rons = [], best = null, q, o, a, i;
    for (i = 1; i < 4; i++) {
      q = (L.from + i) % 4; o = claimOptions(G, q);
      if (!o.any) continue;
      if (q === 0 && !G.auto) a = G.answer || { k: 'pass' };
      else a = cpuClaim(G, q, o);
      if (a.k === 'ron') rons.push(q);
      else if (a.k === 'pon' || a.k === 'kan') best = { q: q, a: a, w: 2 };
      else if (a.k === 'chi' && !best) best = { q: q, a: a, w: 1 };
    }
    G.answer = null;
    if (rons.length) return finish(G, G.opts.doubleRon ? rons : [rons[0]], L.from, L.id, false);
    var t = T(L.id);
    G.P.forEach(function (p, k) { if (k !== L.from && p.waits.indexOf(t) >= 0) { p.temp = true; if (p.riichi) p.perm = true; } });
    if (L.chankan) return kanDraw(G, L.from);
    if (G.pending >= 0) { G.scores[G.pending] -= 1000; G.sticks++; G.pending = -1; }
    if (G.opts.abort) {
      if (G.P.every(function (p) { return p.riichi; })) return abortHand(G, '四家立直');
      if (!G.anyCall && t >= E && t < HAKU && G.P.every(function (p) { return p.river.length === 1 && T(p.river[0].id) === t; })) return abortHand(G, '四風連打');
      if (G.kans === 4 && !G.P.some(function (p) { return p.melds.filter(function (m) { return m.ids.length === 4; }).length === 4; })) return abortHand(G, '四槓散了');
    }
    if (best) {
      var p = G.P[best.q], u;
      a = best.a;
      G.P[L.from].river[G.P[L.from].river.length - 1].c = true;
      G.anyCall = true; G.P.forEach(function (x) { x.ippatsu = false; });
      u = a.k === 'kan' ? p.hand.filter(function (i) { return T(i) === t; }) : a.use;
      p.hand = p.hand.filter(function (i) { return u.indexOf(i) < 0; });
      var ids = u.concat([L.id]).sort(function (x, y) { return x - y; });
      p.melds.push({ k: a.k === 'kan' ? 'minkan' : a.k, t: T(ids[0]), ids: ids, from: L.from, got: L.id });
      p.plan = a.plan || p.plan;
      G.turn = best.q; G.ev = { k: a.k, p: best.q };
      if (a.k === 'kan') return kanDraw(G, best.q);
      G.ban = banFor(a.k, t, u); G.phase = 'act'; G.rinshan = false;
      return;
    }
    G.turn = (L.from + 1) % 4; G.phase = 'draw';
  }

  /* 一手だけ進める。人間の入力待ちなら false */
  function step(G) {
    if (needHuman(G)) return false;
    if (G.phase === 'draw') {
      if (remaining(G) === 0) { exhaustive(G); return true; }
      var p = G.P[G.turn]; p.drawn = G.wall[G.pos++]; G.rinshan = false; G.phase = 'act'; G.ev = { k: 'draw', p: G.turn };
      return true;
    }
    if (G.phase === 'act') {
      if (G.turn === 0 && !G.auto) act(G, { k: 'discard', id: G.P[0].drawn }); /* 立直後の自動ツモ切り */
      else act(G, cpuAct(G));
      return true;
    }
    if (G.phase === 'claim') { resolve(G); return true; }
    return false;
  }

  function up100(n) { return Math.ceil(n / 100) * 100; }
  function finish(G, winners, from, id, tsumo) {
    var R = { k: 'win', tsumo: tsumo, from: from, id: id, wins: [], delta: [0, 0, 0, 0], before: G.scores.slice(), dora: indicators(G), ura: uraIndicators(G) };
    var sticks = G.sticks;
    winners.forEach(function (q, n) {
      var ev = judge(G, q, id, tsumo, !tsumo && G.last.chankan), d = [0, 0, 0, 0], hb = n === 0 ? G.honba : 0, pay, i, txt;
      if (tsumo) {
        if (q === G.dealer) {
          pay = up100(ev.base * 2); txt = pay + '点オール';
          for (i = 0; i < 4; i++) if (i !== q) { d[i] -= pay + hb * 100; d[q] += pay + hb * 100; }
        } else {
          var a = up100(ev.base * 2), b = up100(ev.base); txt = b + '・' + a + '点';
          for (i = 0; i < 4; i++) if (i !== q) { pay = (i === G.dealer ? a : b) + hb * 100; d[i] -= pay; d[q] += pay; }
        }
      } else {
        pay = up100(ev.base * (q === G.dealer ? 6 : 4)); txt = pay + '点';
        d[from] -= pay + hb * 300; d[q] += pay + hb * 300;
      }
      if (n === 0) d[q] += sticks * 1000;
      for (i = 0; i < 4; i++) R.delta[i] += d[i];
      R.wins.push({ p: q, yaku: ev.yaku, han: ev.han, fu: ev.fu, yakuman: ev.yakuman, label: ev.label, text: txt, riichi: G.P[q].riichi });
    });
    G.sticks = 0; G.pending = -1;
    for (var i = 0; i < 4; i++) G.scores[i] += R.delta[i];
    R.renchan = winners.indexOf(G.dealer) >= 0; R.honba = R.renchan ? G.honba + 1 : 0;
    G.ev = { k: tsumo ? 'tsumo' : 'ron', p: winners[0], ps: winners };
    G.result = R; G.phase = 'handEnd'; G.ask = null;
  }
  function exhaustive(G) {
    var R = { k: 'draw', name: '流局', delta: [0, 0, 0, 0], before: G.scores.slice(), tenpai: [], dora: indicators(G) }, i;
    for (i = 0; i < 4; i++) if (G.P[i].waits.length) R.tenpai.push(i);
    var nag = [];
    if (G.opts.nagashi) for (i = 0; i < 4; i++) if (G.P[i].river.length && G.P[i].river.every(function (r) { return !r.c && isYao(T(r.id)); })) nag.push(i);
    if (nag.length) {
      R.name = '流し満貫'; R.nagashi = nag;
      nag.forEach(function (q) { for (var j = 0; j < 4; j++) if (j !== q) { var pay = q === G.dealer || j === G.dealer ? 4000 : 2000; R.delta[j] -= pay; R.delta[q] += pay; } });
    } else if (R.tenpai.length > 0 && R.tenpai.length < 4) {
      for (i = 0; i < 4; i++) R.delta[i] = R.tenpai.indexOf(i) >= 0 ? 3000 / R.tenpai.length : -3000 / (4 - R.tenpai.length);
    }
    for (i = 0; i < 4; i++) G.scores[i] += R.delta[i];
    R.renchan = G.opts.tenpaiRenchan && R.tenpai.indexOf(G.dealer) >= 0; R.honba = G.honba + 1;
    G.ev = { k: 'ryukyoku' }; G.result = R; G.phase = 'handEnd';
  }
  function abortHand(G, name) {
    G.result = { k: 'abort', name: name, delta: [0, 0, 0, 0], before: G.scores.slice(), tenpai: [], renchan: true, honba: G.honba + 1, dora: indicators(G) };
    G.ev = { k: 'ryukyoku' }; G.phase = 'handEnd'; G.ask = null;
  }
  function ranking(G) {
    return [0, 1, 2, 3].sort(function (a, b) { return G.scores[b] - G.scores[a] || (a - G.first + 4) % 4 - (b - G.first + 4) % 4; });
  }
  function nextHand(G) {
    var R = G.result, last = G.opts.length === 'east' ? 0 : 1, top = ranking(G)[0], over = false;
    var target = G.opts.extend ? 30000 : 0, hit = G.scores[top] >= target;
    if (G.opts.tobi && G.scores.some(function (s) { return s < 0; })) over = true;
    else if (R.renchan) {
      if (R.k !== 'abort' && (G.round > last || (G.round === last && G.kyoku === 3)) && top === G.dealer && hit) over = true;
    } else {
      var r = G.round, k = G.kyoku + 1;
      if (k === 4) { k = 0; r++; }
      if (r > last && (hit || r > last + 1)) over = true;
      else { G.round = r; G.kyoku = k; }
    }
    if (!over && G.round > last && G.opts.extend && !R.renchan && hit) over = true;
    if (over) { G.scores[top] += G.sticks * 1000; G.sticks = 0; G.phase = 'gameEnd'; G.ev = { k: 'end' }; return; }
    G.honba = R.honba;
    deal(G);
  }

  /* ---------- CPU(見えている牌だけで判断する) ---------- */
  function lv(G, q) { return G.levels ? G.levels[q] : G.opts.level; }
  function visible(G, q) {
    var v = counts(G.P[q].hand); if (G.P[q].drawn >= 0) v[T(G.P[q].drawn)]++;
    G.P.forEach(function (p) {
      p.melds.forEach(function (m) { m.ids.forEach(function (i) { v[T(i)]++; }); });
      p.river.forEach(function (r) { if (!r.c) v[T(r.id)]++; });
    });
    indicators(G).forEach(function (i) { v[T(i)]++; });
    return v;
  }
  function allowed(plan, t) {
    if (plan === 'tan') return !isYao(t);
    if (plan === 'm' || plan === 'p' || plan === 's') return t >= 27 || ((t / 9) | 0) === 'mps'.indexOf(plan);
    return true;
  }
  function planCounts(c, plan) {
    if (!plan || plan === 'yaku') return c;
    var r = c.slice(); for (var t = 0; t < 34; t++) if (!allowed(plan, t)) r[t] = 0; return r;
  }
  function sh(c, n, plan) { return n || plan ? shantenNormal(planCounts(c, plan), n) : shanten(c, 0); }
  function ukeire(c, n, plan, v, s) {
    var d = planCounts(c, plan), u = 0;
    for (var t = 0; t < 34; t++) {
      if (v[t] >= 4 || !allowed(plan, t)) continue;
      /* まったく関係のない牌は飛ばす */
      if (n && !d[t] && (t >= 27 || !((t % 9 > 0 && d[t - 1]) || (t % 9 < 8 && d[t + 1]) || (t % 9 > 1 && d[t - 2]) || (t % 9 < 7 && d[t + 2]))) && s > 0) continue;
      d = d === c ? c.slice() : d; d[t]++;
      if ((n || plan ? shantenNormal(d, n) : shanten(d, 0)) < s) u += 4 - v[t];
      d[t]--;
    }
    return u;
  }
  function threats(G, q, level) {
    var a = [];
    for (var i = 0; i < 4; i++) if (i !== q) {
      if (G.P[i].riichi) a.push(i);
      else if (level >= 2 && G.P[i].melds.filter(function (m) { return m.k !== 'ankan'; }).length >= 3) a.push(i);
    }
    return a;
  }
  function danger(G, who, t, v) {
    var p = G.P[who], safe = {};
    p.river.forEach(function (r) { safe[T(r.id)] = 1; });
    p.safe.forEach(function (x) { safe[x] = 1; });
    if (safe[t]) return 0;
    if (t >= 27) return v[t] >= 3 ? 0.5 : v[t] === 2 ? 2 : 5;
    var n = t % 9, lo = n < 3 || safe[t - 3], hi = n > 5 || safe[t + 3], suji = lo && hi;
    if (n >= 3 && n <= 5) return suji ? 3.5 : (safe[t - 3] || safe[t + 3]) ? 8 : 12;
    if (n === 0 || n === 8) return suji ? 1.5 : 6;
    if (n === 1 || n === 7) return suji ? 3 : 9;
    return suji ? 4 : 10;
  }
  function yakuhai(G, q, t) { return t >= HAKU || t === E + G.round || t === seatWind(G, q); }

  function chooseDiscard(G, q, list) {
    var p = G.P[q], L = lv(G, q), ids = p.drawn >= 0 ? p.hand.concat([p.drawn]) : p.hand, c = counts(ids), n = p.melds.length;
    var v = visible(G, q), doras = indicators(G).map(function (i) { return doraNext(T(i)); }), th = L >= 1 ? threats(G, q, L) : [];
    var seen = {}, cand = [], bestS = 9, slip = Math.random() < 0.12;
    list.forEach(function (id) {
      var t = T(id), key = t + (isRed(id) && G.opts.red ? 100 : 0); if (seen[key]) return; seen[key] = 1;
      c[t]--; var s = sh(c, n, p.plan); c[t]++;
      if (s < bestS) bestS = s;
      cand.push({ id: id, t: t, s: s });
    });
    cand.forEach(function (x) {
      var t = x.t, k = t % 9, dd = doras.filter(function (d) { return d === t; }).length, val;
      if (t >= 27) val = yakuhai(G, q, t) ? 3 - v[t] * 0.5 : 1 - v[t] * 0.3; else val = k === 0 || k === 8 ? 2 : k === 1 || k === 7 ? 3 : 4;
      val += dd * (L >= 1 ? 4 : 1) + (isRed(x.id) && G.opts.red ? 4 : 0);
      x.score = -x.s * 1000 - val * (L === 0 ? 1.5 : 1);
      if (L >= 1 && x.s <= bestS) {
        c[t]--; var u = ukeire(c, n, p.plan, v, x.s);
        x.u = u; x.score += u * (L >= 2 ? 3 : 2);
        if (L >= 2 && x.s === 1 && u) x.score += secondStep(c, n, p.plan, v) * 2.5;
        c[t]++;
      }
      if (L === 0) x.score += Math.random() * 900; /* よわい: ときどき遠回りする */
      if (L === 1) x.score += Math.random() * (slip ? 900 : 25); /* ふつう: たまに打ち間違える */
      x.d = 0; th.forEach(function (w) { x.d = Math.max(x.d, danger(G, w, t, v) * (w === G.dealer ? 1.2 : 1)); });
    });
    if (th.length) {
      var value = countDora(ids.concat([].concat.apply([], p.melds.map(function (m) { return m.ids; }))), indicators(G)) + (G.opts.red ? ids.filter(isRed).length : 0);
      var fold = L === 1 ? bestS >= 3 : (bestS >= 2 || (bestS === 1 && value < 2));
      if (L >= 2 && bestS === 0 && remaining(G) < 8 && value < 2) fold = fold || cand.every(function (x) { return x.s > 0 || x.d >= 10; });
      cand.forEach(function (x) { x.score = fold ? -x.d * 1000 + x.score / 100 : x.score - x.d * (L >= 2 ? (bestS === 0 ? 4 : 25) : 3); });
    }
    cand.sort(function (a, b) { return b.score - a.score; });
    return cand[0];
  }
  function secondStep(c, n, plan, v) { /* 一向聴: 聴牌したときの待ちの広さの期待値 */
    var sum = 0, w = 0, t, d;
    for (t = 0; t < 34; t++) {
      if (v[t] >= 4 || !allowed(plan, t)) continue;
      c[t]++;
      if (sh(c, n, plan) === 0) {
        var best = 0; v[t]++;
        for (d = 0; d < 34; d++) if (c[d] && d !== t) {
          c[d]--;
          if (sh(c, n, plan) === 0) best = Math.max(best, ukeire(c, n, plan, v, 0));
          c[d]++;
        }
        v[t]--; sum += best * (4 - v[t]); w += 4 - v[t];
      }
      c[t]--;
    }
    return w ? sum / w : 0;
  }

  function cpuAct(G) {
    var q = G.turn, p = G.P[q], L = lv(G, q), a = acts(G);
    if (a.tsumo) return { k: 'tsumo' };
    if (a.kyushu) {
      var c0 = counts(p.hand.concat([p.drawn]));
      if (shanten(c0, 0) >= 3) return { k: 'kyushu' };
    }
    var th = threats(G, q, L), i, c, s0;
    if (a.ankan.length || (L >= 1 && a.kakan.length)) {
      c = counts(p.hand.concat([p.drawn])); s0 = sh(c, p.melds.length, p.plan);
      for (i = 0; i < a.ankan.length; i++) {
        var c2 = c.slice(); c2[a.ankan[i]] = 0;
        if (allowed(p.plan, a.ankan[i]) && sh(c2, p.melds.length + 1, p.plan) <= s0 && (!th.length || p.riichi || s0 <= 0)) return { k: 'ankan', t: a.ankan[i] };
      }
      for (i = 0; i < a.kakan.length; i++) {
        var c3 = c.slice(); c3[T(a.kakan[i])]--;
        if (!p.riichi && !th.length && s0 <= 1 && sh(c3, p.melds.length, p.plan) <= s0) return { k: 'kakan', id: a.kakan[i] };
      }
    }
    if (p.riichi) return { k: 'discard', id: p.drawn };
    var x = chooseDiscard(G, q, a.discards);
    if (a.riichi.indexOf(x.id) >= 0) {
      c = counts(p.hand.concat([p.drawn])); c[x.t]--;
      var w = waitsOf(c, p.melds.length), v = visible(G, q), live = 0;
      w.forEach(function (t) { live += 4 - v[t]; });
      var ok = L === 0 ? Math.random() < 0.5 : live >= (L === 1 ? 1 : 2);
      if (ok) return { k: 'riichi', id: x.id };
    }
    return { k: 'discard', id: x.id };
  }

  function callPlan(G, q, hand, melds) {
    if (melds.some(function (m) { return m.k !== 'chi' && yakuhai(G, q, m.t); })) return 'yaku';
    var c = counts(hand), t;
    for (t = 27; t < 34; t++) if (c[t] >= 3 && yakuhai(G, q, t)) return 'yaku';
    var yao = 0, s = [0, 0, 0]; for (t = 0; t < 34; t++) { if (isYao(t)) yao += c[t]; if (t < 27) s[(t / 9) | 0] += c[t]; }
    if (G.opts.kuitan && yao <= 2 && melds.every(function (m) { return m.ids.every(function (i) { return !isYao(T(i)); }); })) return 'tan';
    for (var k = 0; k < 3; k++) {
      var off = s[(k + 1) % 3] + s[(k + 2) % 3];
      if (off <= 2 && melds.every(function (m) { return m.t >= 27 || ((m.t / 9) | 0) === k; })) return 'mps'[k];
    }
    return '';
  }
  function cpuClaim(G, q, o) {
    if (o.ron) return { k: 'ron' };
    var p = G.P[q], L = lv(G, q), t = T(G.last.id), pass = { k: 'pass' };
    if (L === 0 && (Math.random() < 0.6 || !yakuhai(G, q, t))) return pass;
    var c = counts(p.hand), n = p.melds.length, s0 = sh(c, n, p.plan), best = null;
    if (threats(G, q, L).length && s0 > 1) return pass;
    var doras = countDora(tilesAll(p).concat([G.last.id]), indicators(G)) + (G.opts.red ? tilesAll(p).filter(isRed).length : 0);
    function tryCall(k, use) {
      var h = p.hand.filter(function (i) { return use.indexOf(i) < 0; });
      var ms = p.melds.concat([{ k: k, t: Math.min(t, T(use[0])), ids: use.concat([G.last.id]) }]);
      var plan = callPlan(G, q, h, ms); if (!plan) return;
      var ban = banFor(k, t, use), cc = counts(h), s = 9;
      h.forEach(function (i) { var x = T(i); if (ban.indexOf(x) >= 0) return; cc[x]--; s = Math.min(s, sh(cc, n + 1, plan)); cc[x]++; });
      var ref = n ? s0 : shanten(c, 0), ok = s < ref;
      if (plan !== 'yaku' && s > (doras >= 2 ? 2 : 1)) ok = false;
      if (L >= 2 && !n && ref <= 1 && doras === 0 && remaining(G) > 30 && k === 'chi') ok = false; /* 門前で立直が狙える */
      if (L >= 1 && k === 'pon' && yakuhai(G, q, t) && s <= ref && s <= 3) ok = true;
      if (ok && (!best || s < best.s)) best = { k: k, use: use, plan: plan, s: s };
    }
    o.pon.forEach(function (u) { tryCall('pon', u); });
    o.chi.forEach(function (u) { tryCall('chi', u); });
    return best || pass;
  }

  return {
    T: T, isRed: isRed, isYao: isYao, counts: counts, shanten: shanten, waitsOf: waitsOf, evaluate: evaluate, scoreOf: scoreOf,
    DEFAULTS: DEFAULTS, newGame: newGame, step: step, act: act, acts: acts, answer: answer, needHuman: needHuman, nextHand: nextHand,
    remaining: remaining, seatWind: seatWind, indicators: indicators, uraIndicators: uraIndicators, furiten: furiten, ranking: ranking, judge: judge, doraNext: doraNext,
    claimOptions: claimOptions
  };
})();
if (typeof module !== 'undefined') module.exports = MJ;
