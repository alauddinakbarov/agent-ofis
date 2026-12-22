// node sxf-house/prototype/build.js — calc.js'ni sahifaga joylab index.html yasaydi
const fs = require('fs'), path = require('path');
const dir = __dirname;
const calc = fs.readFileSync(path.join(dir, '..', 'calc.js'), 'utf8');
const tpl = fs.readFileSync(path.join(dir, 'template.html'), 'utf8');
fs.writeFileSync(path.join(dir, 'index.html'), tpl.replace('/*CALC*/', () => calc));
console.log('index.html yozildi');
