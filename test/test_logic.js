const L = require(process.argv[2]);
let fail = 0;
function ok(cond, msg){ if(!cond){fail++; console.log('FAIL', msg);} }
const N=null;
// 1. thang hang ke nhau
let b=[[0,0,1],[2,3,1]];
ok(L.findPath(b,[0,0],[0,1]), 'adjacent');
// 2. bi chan, phai di vong ngoai
b=[[0,1,0],[2,3,4]];
let p=L.findPath(b,[0,0],[0,2]);
ok(p && p.some(q=>q[0]===-1), 'around top edge '+JSON.stringify(p));
// 3. can 3 lan re -> khong duoc
b=[[1,1,1,1,1],
   [1,0,1,N,1],
   [1,1,1,1,1],
   [1,N,1,0,1],
   [1,1,1,1,1]];
ok(!L.findPath(b,[1,1],[3,3]), 'blocked inside');
// 4. L-shape 1 lan re
b=[[0,N,N],[1,1,N],[1,1,0]];
p=L.findPath(b,[0,0],[2,2]); ok(p && p.length<=4, 'one turn '+JSON.stringify(p));
// 5. Z-shape 2 lan re ben trong
b=[[0,N,1],[1,N,1],[1,N,0]];
p=L.findPath(b,[0,0],[2,2]); ok(p, 'z shape '+JSON.stringify(p));
// kiem tra moi duong toi da 4 diem va cac doan thang
function validPath(board,p){ if(p.length>4) return false;
  for(let i=1;i<p.length;i++){ if(p[i][0]!==p[i-1][0]&&p[i][1]!==p[i-1][1]) return false; } return true;}
// 6. canMatch khac loai
b=[[0,1]]; ok(!L.canMatch(b,[0,0],[0,1]),'diff types');
// 7. Sinh ban & giai duoc tren nhieu hinh
for(const shape of L.SHAPES){
  for(let s=1;s<=15;s++){
    const g=L.generateBoard({rows:8,cols:6,shape,numTypes:10,seed:s*7+shape.length});
    const cnt=L.remaining(g.board);
    ok(cnt%2===0 && cnt>0, shape+' even '+cnt);
    // giai bang thu tu nguoc da biet: thu tham lam
    ok(L.solveGreedy(g.board,40,s), shape+' solvable seed '+s);
    // kiem tra moi loai chan
    const c={}; g.board.flat().forEach(v=>{if(v!==null)c[v]=(c[v]||0)+1});
    ok(Object.values(c).every(x=>x%2===0), 'pairs even');
  }
}
// 8. path hop le tren ban lon
const g=L.generateBoard({rows:10,cols:8,numTypes:12,seed:3});
let bb=g.board, moves=0;
while(true){ const h=L.findHint(bb); if(!h) break; ok(validPath(bb,h.path),'valid path'); L.removePair(bb,h.a,h.b); moves++; }
// 9. xao tron khi ket
const g2=L.generateBoard({rows:8,cols:8,numTypes:16,seed:9});
const before=JSON.stringify(g2.board.flat().map(v=>v===null)) ;
L.shuffleBoard(g2.board,5);
ok(JSON.stringify(g2.board.flat().map(v=>v===null))===before,'shuffle keeps positions');
ok(L.solveGreedy(g2.board,40,2),'shuffle solvable');
// 10. deadlock: 2x2 cheo bi chan
b=[[0,1],[1,0]]; ok(!L.hasMoves(b),'2x2 diagonal is deadlock');
b=[[0,1],[0,1]]; ok(L.hasMoves(b),'has move');
b=[[2,2,2,2],[2,0,1,2],[2,1,0,2],[2,2,2,2]].map(r=>r.map(v=>v===2?3:v));
// all 3s around - 3s have moves; test remove 3s then
// 11. hieu nang
let t=Date.now(); for(let i=0;i<5;i++) L.generateBoard({rows:12,cols:10,numTypes:20,seed:i}); 
console.log('gen 12x10 x5 ms', Date.now()-t);
// 13. settle (Động đất)
{ const rng=L.makeRng(5); let bad=0;
  for(const shape of L.SHAPES) for(const dir of ['left','right','up','down','out','in']) for(let k=0;k<8;k++){
    const g=L.generateBoard({rows:8,cols:6,shape,numTypes:10,seed:k+3});
    // xóa ngẫu nhiên vài cặp để có chỗ trống
    const b=g.board; const cells=[]; b.forEach((row,r)=>row.forEach((v,c)=>{ if(v!==null) cells.push([r,c]); }));
    L.shuffleArr(cells,rng); for(let i=0;i<20;i++){ b[cells[i][0]][cells[i][1]]=null; }
    const before=b.flat().filter(v=>v!==null).sort().join(',');
    const copy=b.map(r=>r.slice());
    const moves=L.settle(b,g.mask,dir);
    const after=b.flat().filter(v=>v!==null).sort().join(',');
    if(before!==after) bad++;                       // không mất/đổi ô
    b.forEach((row,r)=>row.forEach((v,c)=>{ if(v!==null && !g.mask[r][c]) bad++; })); // chỉ ô thuộc hình
    moves.forEach(m=>{ if(copy[m.from[0]][m.from[1]]!==b[m.to[0]][m.to[1]]) bad++; }); // moves đúng ô
    const again=L.settle(b.map(r=>r.slice()),g.mask,dir); if(again.length && (dir==='left'||dir==='right'||dir==='up'||dir==='down')) bad++; // ổn định
  }
  console.log(bad?'FAIL settle '+bad:'settle ok'); if(bad) fail++; }
console.log(fail? fail+' FAILED':'ALL PASS');
// 12. doi chieu reachableEmpty voi findPath
{ const rng=L.makeRng(42); let bad=0;
  for(let k=0;k<200;k++){ const R=3+Math.floor(rng()*6), C=3+Math.floor(rng()*6);
    const b=[...Array(R)].map(()=>[...Array(C)].map(()=>rng()<0.5?1:null));
    const a=[Math.floor(rng()*R),Math.floor(rng()*C)];
    const reach=L.reachableEmpty(b,a);
    for(let r=0;r<R;r++)for(let c=0;c<C;c++){ if(b[r][c]!==null||(r===a[0]&&c===a[1]))continue;
      if(!!reach[r*C+c]!==!!L.findPath(b,a,[r,c])) bad++; } }
  console.log(bad?'FAIL reach mismatch '+bad:'reach ok'); }
