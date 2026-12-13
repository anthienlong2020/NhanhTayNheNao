const fs=require('fs'),path=require('path');
const d=process.argv[2];
const logic=fs.readFileSync(path.join(d,'src/logic.js'),'utf8');
const ui=fs.readFileSync(path.join(d,'src/ui.html'),'utf8');
fs.writeFileSync(path.join(d,'dist/index.html'), ui.replace('/*__LOGIC__*/', ()=>logic));
console.log('built', fs.statSync(path.join(d,'dist/index.html')).size);
