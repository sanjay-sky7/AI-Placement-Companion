import {match,parseResume,parseJob} from './matching';
let input='';process.stdin.setEncoding('utf8');process.stdin.on('data',(x:string)=>input+=x);process.stdin.on('end',()=>{try{const d=JSON.parse(input);console.log(JSON.stringify(d.action==='resume'?parseResume(d.text):d.action==='job'?parseJob(d.text):match(d.resume,d.job)));}catch(e){console.error(String(e));process.exitCode=1;}});
declare const process:any;
