"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
const matching_1 = require("./matching");
let input = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', (x) => input += x);
process.stdin.on('end', () => { try {
    const d = JSON.parse(input);
    console.log(JSON.stringify(d.action === 'resume' ? (0, matching_1.parseResume)(d.text) : d.action === 'job' ? (0, matching_1.parseJob)(d.text) : (0, matching_1.match)(d.resume, d.job)));
}
catch (e) {
    console.error(String(e));
    process.exitCode = 1;
} });
