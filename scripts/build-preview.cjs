const ts=require('typescript'), fs=require('fs');
const src=fs.readFileSync('src/main.tsx','utf8').replace(/^import .*\n/gm,'').replace('export default App;','').replace("createRoot(document.getElementById('root')!).render(<App/>);","ReactDOM.render(<App/>, document.getElementById('root'));");
const r=ts.transpileModule(src,{compilerOptions:{target:ts.ScriptTarget.ES2019,jsx:ts.JsxEmit.React,module:ts.ModuleKind.None},reportDiagnostics:true});
if(r.diagnostics.length){console.error(r.diagnostics.map(x=>ts.flattenDiagnosticMessageText(x.messageText,'\n')));process.exit(1)}
const shim='function PreviewFragment(props){return React.createElement("div",{style:{display:"contents"}},props.children)}\n';
fs.writeFileSync('preview/assets/app.js',shim+r.outputText.replace(/React\.Fragment/g,'PreviewFragment'));
fs.writeFileSync('preview/assets/app.css',fs.readFileSync('src/style.css','utf8').replace(/^@tailwind .*\n/gm,''));
