/* NhanhTayLeMat - phan LOGIC (khong phu thuoc giao dien)
 * Ban (board) = luoi rows x cols. Moi o: null (trong / ngoai hinh) hoac so loai anh (0..N-1).
 * mask[r][c] = true neu o thuoc hinh (vuong, kim tu thap, tim...).
 * Duong noi: toi da 3 doan thang vuong goc (<= 2 lan re), duoc di vong ra ngoai ban.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.GameLogic = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  // ---------- Tien ich ----------
  function makeRng(seed) {
    if (seed === undefined || seed === null) return Math.random;
    var s = seed >>> 0; // mulberry32
    return function () {
      s = (s + 0x6D2B79F5) >>> 0;
      var t = s;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function shuffleArr(a, rng) {
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(rng() * (i + 1));
      var t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }

  // ---------- Hinh dang (mask) ----------
  // Tra ve mask rows x cols, so o luon chan.
  function makeMask(shape, rows, cols) {
    var m = [];
    for (var r = 0; r < rows; r++) {
      m.push([]);
      for (var c = 0; c < cols; c++) {
        // toa do chuan hoa -1..1 (tam o)
        var x = ((c + 0.5) / cols) * 2 - 1;
        var y = ((r + 0.5) / rows) * 2 - 1;
        m[r].push(inShape(shape, x, y, r, c, rows, cols));
      }
    }
    // dam bao so o chan: bo 1 o gan tam nhat neu le
    var cells = countMask(m);
    if (cells % 2 === 1) {
      var best = null, bd = Infinity;
      for (r = 0; r < rows; r++) for (c = 0; c < cols; c++) if (m[r][c]) {
        var d = Math.abs(r - (rows - 1) / 2) + Math.abs(c - (cols - 1) / 2);
        if (d < bd) { bd = d; best = [r, c]; }
      }
      if (best) m[best[0]][best[1]] = false;
    }
    return m;
  }
  function countMask(m) {
    var n = 0;
    for (var r = 0; r < m.length; r++) for (var c = 0; c < m[r].length; c++) if (m[r][c]) n++;
    return n;
  }
  function inShape(shape, x, y, r, c, rows, cols) {
    switch (shape) {
      case 'pyramid': { // tang tu tren xuong
        var w = (r + 1) / rows; // ty le do rong cua hang
        return Math.abs(x) <= w + 1e-9;
      }
      case 'diamond': return Math.abs(x) + Math.abs(y) <= 1.0 + 1e-9;
      case 'circle': return x * x + y * y <= 1.0 + 1e-9;
      case 'heart': {
        var X = x * 1.2, Y = -y * 1.25 + 0.25;
        var a = X * X + Y * Y - 1;
        return a * a * a - X * X * Y * Y * Y <= 0;
      }
      case 'star': {
        var ang = Math.atan2(y, x), rad = Math.sqrt(x * x + y * y);
        var k = 5, rr = 0.55 + 0.45 * Math.pow(Math.abs(Math.cos((k * (ang + Math.PI / 2)) / 2)), 1.6);
        return rad <= rr * 1.02;
      }
      default: return true; // 'rect'
    }
  }

  // ---------- Tim duong (<= 2 lan re) ----------
  // Luoi dem: them 1 vien xung quanh de duong di vong ngoai ban.
  // passable(r,c): o trong, o ngoai hinh, hoac vien ngoai.
  function findPath(board, a, b) {
    if (!a || !b) return null;
    if (a[0] === b[0] && a[1] === b[1]) return null;
    var rows = board.length, cols = board[0].length;
    var R = rows + 2, C = cols + 2;
    function free(r, c) { // toa do luoi dem
      if (r < 0 || c < 0 || r >= R || c >= C) return false;
      if (r === 0 || c === 0 || r === R - 1 || c === C - 1) return true;
      return board[r - 1][c - 1] === null;
    }
    var sr = a[0] + 1, sc = a[1] + 1, tr = b[0] + 1, tc = b[1] + 1;
    var DR = [-1, 1, 0, 0], DC = [0, 0, -1, 1];
    // turns[r][c][d] = so lan re it nhat khi den (r,c) theo huong d
    var INF = 99, turns = new Array(R * C * 4).fill(INF), prev = new Array(R * C * 4).fill(-1);
    var queue = [], head = 0;
    function idx(r, c, d) { return (r * C + c) * 4 + d; }
    // BFS theo "doan thang": moi lan lay ra, keo dai het huong (0-1 BFS kieu lop)
    for (var d = 0; d < 4; d++) {
      var r = sr + DR[d], c = sc + DC[d];
      while (true) {
        if (r === tr && c === tc) return buildPath(prev, idx(sr, sc, 0), -1, [sr, sc], r, c, d, idx, C, true, turnsNoop);
        if (!free(r, c)) break;
        var i = idx(r, c, d);
        if (turns[i] > 0) { turns[i] = 0; prev[i] = -1; queue.push(i); }
        r += DR[d]; c += DC[d];
      }
    }
    function turnsNoop() {}
    while (head < queue.length) {
      var cur = queue[head++];
      var cd = cur % 4, cell = (cur - cd) / 4, cr = Math.floor(cell / C), cc = cell % C;
      var t = turns[cur];
      if (t >= 2) continue;
      for (var nd = 0; nd < 4; nd++) {
        if (nd === cd || nd === (cd ^ 1)) continue; // chi re vuong goc
        var nr = cr + DR[nd], nc = cc + DC[nd], from = cur;
        while (true) {
          if (nr === tr && nc === tc) {
            return tracePath(prev, from, [sr, sc], [nr, nc], C);
          }
          if (!free(nr, nc)) break;
          var ni = idx(nr, nc, nd);
          if (turns[ni] > t + 1) { turns[ni] = t + 1; prev[ni] = cur; queue.push(ni); }
          else break;
          nr += DR[nd]; nc += DC[nd];
        }
      }
    }
    return null;
  }
  // Cac o TRONG trong ban noi duoc tu a (<= 2 lan re). Tra ve mang co rows*cols.
  function reachableEmpty(board, a) {
    var rows = board.length, cols = board[0].length, R = rows + 2, C = cols + 2;
    var out = new Uint8Array(rows * cols);
    function free(r, c) {
      if (r < 0 || c < 0 || r >= R || c >= C) return false;
      if (r === 0 || c === 0 || r === R - 1 || c === C - 1) return true;
      return board[r - 1][c - 1] === null;
    }
    var DR = [-1, 1, 0, 0], DC = [0, 0, -1, 1];
    var best = new Uint8Array(R * C * 4).fill(9), q = [], h = 0;
    q.push([a[0] + 1, a[1] + 1, -1, -1]);
    while (h < q.length) {
      var s = q[h++], t = s[3];
      for (var d = 0; d < 4; d++) {
        if (s[2] !== -1 && (d === s[2] || d === (s[2] ^ 1))) continue;
        var nt = t + 1; if (nt > 2) continue;
        var r = s[0] + DR[d], c = s[1] + DC[d];
        while (free(r, c)) {
          var i = (r * C + c) * 4 + d;
          if (best[i] <= nt) break;
          best[i] = nt;
          if (r > 0 && c > 0 && r < R - 1 && c < C - 1) out[(r - 1) * cols + (c - 1)] = 1;
          q.push([r, c, d, nt]);
          r += DR[d]; c += DC[d];
        }
      }
    }
    return out;
  }
  // Duong thang khong re: a -> b truc tiep
  function buildPath(prev, _s, _x, start, r, c) {
    return toBoardCoords([start, [r, c]]);
  }
  // Lan nguoc cac diem re. 'from' la trang thai cuoi cung truoc doan cuoi.
  function tracePath(prev, from, start, end, C) {
    var pts = [end];
    var cur = from;
    while (cur !== -1) {
      var cell = (cur - (cur % 4)) / 4;
      pts.push([Math.floor(cell / C), cell % C]); // diem re
      cur = prev[cur];
    }
    pts.push(start);
    pts.reverse();
    return toBoardCoords(pts);
  }
  // Chuyen ve toa do ban that (co the -1 hoac rows/cols = ngoai ban)
  function toBoardCoords(pts) {
    return pts.map(function (p) { return [p[0] - 1, p[1] - 1]; });
  }

  // ---------- Tao ban ----------
  // opts: {rows, cols, shape, numTypes, seed}
  // Dam bao giai duoc: xep nguoc - dat tung cap vao 2 o trong noi duoc voi nhau
  // (theo cac o da dat). Go theo thu tu nguoc lai luon hop le.
  function generateBoard(opts) {
    var rows = opts.rows, cols = opts.cols;
    var rng = makeRng(opts.seed);
    var mask = opts.mask || makeMask(opts.shape || 'rect', rows, cols);
    var cells = [];
    for (var r = 0; r < rows; r++) for (var c = 0; c < cols; c++) if (mask[r][c]) cells.push([r, c]);
    var pairs = cells.length / 2;
    var types = pairTypes(pairs, opts.numTypes, rng);
    var board = placeSolvable(rows, cols, cells, types, rng);
    return { rows: rows, cols: cols, mask: mask, board: board };
  }
  // Danh sach loai cho tung cap. N anh < so cap: lap lai; N > so cap: lay ngau nhien.
  function pairTypes(pairs, numTypes, rng) {
    var order = shuffleArr(Array.from({ length: numTypes }, function (_, i) { return i; }), rng);
    var out = [];
    for (var i = 0; i < pairs; i++) out.push(order[i % numTypes]);
    return shuffleArr(out, rng);
  }
  // Dat cac cap (types[i]) vao cac o 'cells' sao cho go duoc het.
  function placeSolvable(rows, cols, cells, types, rng, maxTries) {
    maxTries = maxTries || 60;
    for (var attempt = 0; attempt < maxTries; attempt++) {
      var board = emptyBoard(rows, cols);
      var open = shuffleArr(cells.slice(), rng);
      var ok = true;
      // dat tu cuoi (cap go sau cung) - thu tu dat la nguoc thu tu go
      for (var p = 0; p < types.length && ok; p++) {
        var placed = false;
        // thu vai o bat dau
        var starts = Math.min(open.length, 12);
        for (var s = 0; s < starts && !placed; s++) {
          var ai = Math.floor(rng() * open.length);
          var A = open[ai];
          var reach = reachableEmpty(board, A);
          var cands = [];
          for (var j = 0; j < open.length; j++) {
            if (j === ai) continue;
            if (reach[open[j][0] * cols + open[j][1]]) cands.push(j);
          }
          if (cands.length) {
            var bj = cands[Math.floor(rng() * cands.length)];
            var B = open[bj];
            board[A[0]][A[1]] = types[p];
            board[B[0]][B[1]] = types[p];
            // xoa 2 phan tu khoi open
            var hi = Math.max(ai, bj), lo = Math.min(ai, bj);
            open.splice(hi, 1); open.splice(lo, 1);
            placed = true;
          }
        }
        if (!placed) ok = false;
      }
      if (ok) return board;
    }
    // Du phong (gan nhu khong xay ra): xep ngau nhien
    var b2 = emptyBoard(rows, cols), all = [];
    types.forEach(function (t) { all.push(t, t); });
    shuffleArr(all, rng);
    cells.forEach(function (p, i) { b2[p[0]][p[1]] = all[i]; });
    return b2;
  }
  function emptyBoard(rows, cols) {
    var b = [];
    for (var r = 0; r < rows; r++) b.push(new Array(cols).fill(null));
    return b;
  }

  // ---------- Luat choi ----------
  function canMatch(board, a, b) {
    if (a[0] === b[0] && a[1] === b[1]) return null;
    var va = board[a[0]][a[1]], vb = board[b[0]][b[1]];
    if (va === null || vb === null || va !== vb) return null;
    return findPath(board, a, b);
  }
  // Go cap: tra ve duong noi (de ve) hoac null
  function removePair(board, a, b) {
    var path = canMatch(board, a, b);
    if (!path) return null;
    board[a[0]][a[1]] = null;
    board[b[0]][b[1]] = null;
    return path;
  }
  // Goi y: tra ve {a, b, path} hoac null (het nuoc)
  function findHint(board, rng) {
    var groups = {};
    for (var r = 0; r < board.length; r++) for (var c = 0; c < board[r].length; c++) {
      var v = board[r][c];
      if (v !== null) (groups[v] = groups[v] || []).push([r, c]);
    }
    var keys = Object.keys(groups);
    if (rng) shuffleArr(keys, rng);
    for (var k = 0; k < keys.length; k++) {
      var g = groups[keys[k]];
      for (var i = 0; i < g.length; i++) for (var j = i + 1; j < g.length; j++) {
        var p = findPath(board, g[i], g[j]);
        if (p) return { a: g[i], b: g[j], path: p };
      }
    }
    return null;
  }
  function hasMoves(board) { return findHint(board) !== null; }
  function remaining(board) {
    var n = 0;
    for (var r = 0; r < board.length; r++) for (var c = 0; c < board[r].length; c++) if (board[r][c] !== null) n++;
    return n;
  }
  function isCleared(board) { return remaining(board) === 0; }

  // Xao tron: giu nguyen vi tri cac o con lai, sap xep lai anh sao cho
  // van go duoc het (dung lai thuat toan xep nguoc). Sua board tai cho.
  function shuffleBoard(board, seed) {
    var rng = makeRng(seed);
    var rows = board.length, cols = board[0].length;
    var cells = [], counts = {};
    for (var r = 0; r < rows; r++) for (var c = 0; c < cols; c++) {
      var v = board[r][c];
      if (v !== null) { cells.push([r, c]); counts[v] = (counts[v] || 0) + 1; }
    }
    if (!cells.length) return board;
    var types = [];
    Object.keys(counts).forEach(function (k) {
      for (var i = 0; i < counts[k] / 2; i++) types.push(+k);
    });
    shuffleArr(types, rng);
    var nb = placeSolvable(rows, cols, cells, types, rng);
    for (r = 0; r < rows; r++) for (c = 0; c < cols; c++) board[r][c] = nb[r][c];
    return board;
  }

  // Kiem tra giai duoc (thu tham lam nhieu lan) - dung cho test
  function solveGreedy(board, tries, seed) {
    var rng = makeRng(seed === undefined ? 1 : seed);
    for (var t = 0; t < (tries || 20); t++) {
      var b = board.map(function (row) { return row.slice(); });
      while (true) {
        var h = findHint(b, rng);
        if (!h) break;
        removePair(b, h.a, h.b);
      }
      if (isCleared(b)) return true;
    }
    return false;
  }


  // ---------- Chế độ Động đất: dồn các ô còn lại về một phía ----------
  // dir: 'left' | 'right' | 'up' | 'down' | 'out' (từ trong ra ngoài) | 'in' (từ ngoài vào tâm)
  // Sửa board tại chỗ. Trả về danh sách {from:[r,c], to:[r,c]} cho các ô đã đổi chỗ.
  function settle(board, mask, dir) {
    var rows = board.length, cols = board[0].length, ids = [], r, c;
    for (r = 0; r < rows; r++) { ids.push([]); for (c = 0; c < cols; c++) ids[r].push(board[r][c] === null ? -1 : r * cols + c); }
    // cells: các ô thuộc hình theo thứ tự; towardStart: dồn về đầu dãy
    function compact(cells, towardStart) {
      var items = [];
      cells.forEach(function (p) { if (board[p[0]][p[1]] !== null) items.push([board[p[0]][p[1]], ids[p[0]][p[1]]]); });
      cells.forEach(function (p) { board[p[0]][p[1]] = null; ids[p[0]][p[1]] = -1; });
      var off = towardStart ? 0 : cells.length - items.length;
      items.forEach(function (it, i) { var p = cells[off + i]; board[p[0]][p[1]] = it[0]; ids[p[0]][p[1]] = it[1]; });
    }
    function rowCells(rr, c0, c1) { var a = []; for (var cc = c0; cc <= c1; cc++) if (mask[rr][cc]) a.push([rr, cc]); return a; }
    function colCells(cc, r0, r1) { var a = []; for (var rr = r0; rr <= r1; rr++) if (mask[rr][cc]) a.push([rr, cc]); return a; }
    var midC = Math.floor((cols - 1) / 2), midR = Math.floor((rows - 1) / 2);
    if (dir === 'left' || dir === 'right') { for (r = 0; r < rows; r++) compact(rowCells(r, 0, cols - 1), dir === 'left'); }
    else if (dir === 'up' || dir === 'down') { for (c = 0; c < cols; c++) compact(colCells(c, 0, rows - 1), dir === 'up'); }
    else if (dir === 'out' || dir === 'in') {
      var out = dir === 'out';
      for (r = 0; r < rows; r++) { compact(rowCells(r, 0, midC), out); compact(rowCells(r, midC + 1, cols - 1), !out); }
      for (c = 0; c < cols; c++) { compact(colCells(c, 0, midR), out); compact(colCells(c, midR + 1, rows - 1), !out); }
    }
    var moves = [];
    for (r = 0; r < rows; r++) for (c = 0; c < cols; c++) {
      var id = ids[r][c];
      if (id >= 0 && id !== r * cols + c) moves.push({ from: [Math.floor(id / cols), id % cols], to: [r, c] });
    }
    return moves;
  }
  var QUAKE_DIRS = ['left', 'right', 'down', 'up', 'out', 'in'];

  return {
    settle: settle, QUAKE_DIRS: QUAKE_DIRS,
    makeRng: makeRng, shuffleArr: shuffleArr,
    makeMask: makeMask, countMask: countMask,
    findPath: findPath, reachableEmpty: reachableEmpty, canMatch: canMatch, removePair: removePair,
    generateBoard: generateBoard, findHint: findHint, hasMoves: hasMoves,
    remaining: remaining, isCleared: isCleared, shuffleBoard: shuffleBoard,
    solveGreedy: solveGreedy,
    SHAPES: ['rect', 'pyramid', 'diamond', 'circle', 'heart', 'star']
  };
});
