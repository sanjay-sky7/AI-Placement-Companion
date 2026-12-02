import os,sys,tempfile,json
from pathlib import Path
OUTPUT=Path(os.getenv('ASCEND_SCREENSHOTS', tempfile.mkdtemp(prefix='ascend-screenshots-')))
OUTPUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,os.getcwd());os.environ['PLACEMENT_DB']=str(Path(tempfile.mkdtemp())/'browser.sqlite3');os.environ['LOCAL_PREVIEW']='1';os.environ.pop('AI_API_KEY',None)
from server.app import app
from fastapi.testclient import TestClient
from playwright.sync_api import sync_playwright
client=TestClient(app,headers={'X-Workspace-Request':'1'})
client.post('/api/signup',json={'name':'Alex Morgan','email':'alex@example.test','password':'password123'})
# Route requests through a real ASGI test client, avoiding managed-browser loopback restrictions.
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);ctx=b.new_context(viewport={'width':1500,'height':1020},accept_downloads=True);page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 def bridge(path,method,body):
  import base64
  res=client.request(method,path,headers={'Content-Type':'application/json','X-Workspace-Request':'1'},content=body)
  return {'status':res.status_code,'body':base64.b64encode(res.content).decode(),'headers':dict(res.headers)}
 page.expose_function('backend',bridge)
 page.set_content('<html><head><style>'+Path('preview/assets/app.css').read_text()+'</style></head><body><div id="root"></div></body></html>')
 page.evaluate("""() => {window.fetch=async(path, opts={})=>{const r=await window.backend(path,opts.method||'GET',opts.body||null);const bytes=Uint8Array.from(atob(r.body), c=>c.charCodeAt(0));return new Response(bytes,{status:r.status,headers:r.headers})}}""")
 for asset in ('react.js','react-dom.js','app.js'):page.add_script_tag(content=Path('preview/assets/'+asset).read_text())
 page.get_by_text('Build momentum,').wait_for(timeout=3000);page.screenshot(path=str(OUTPUT/'ascend-v2-dashboard.png'),full_page=True)
 page.get_by_role('button',name='Resume & CV maker',exact=True).click();page.get_by_label('Draft title').fill('Software engineering resume');page.get_by_label('Professional headline').fill('Software Engineering Student');page.get_by_label('Contact & links').fill('alex@example.test · github.com/example');page.get_by_label('Professional summary').fill('Software engineering student with hands-on experience building responsive web applications.');page.get_by_label('Technical & professional skills').fill('JavaScript, React, Python, SQL, Git');page.get_by_label('Projects',exact=True).fill('Campus Dashboard — Built a responsive React dashboard and integrated a REST API.');page.get_by_label('Education',exact=True).fill('Bachelor of Technology — Computer Science');page.get_by_role('button',name='Modern Teal editorial accents').click();page.get_by_role('button',name='Save draft').click();page.get_by_text('Document saved privately.').wait_for();page.evaluate('window.scrollTo(0,0)');page.screenshot(path=str(OUTPUT/'ascend-v2-builder.png'));
 with page.expect_download(timeout=10000) as dl:page.get_by_role('button',name='↓ PDF').click()
 assert dl.value.suggested_filename.endswith('.pdf');page.get_by_role('button',name='Cover letters',exact=True).click();page.get_by_label('Role',exact=True).fill('Software Engineer Intern');page.get_by_label('Company',exact=True).fill('Example Technologies');page.get_by_label('Relevant evidence (used to draft letter)').fill('Built a REST API and a React dashboard.');page.get_by_role('button',name='Generate template draft').click();page.get_by_text('Template draft (not AI)',exact=True).wait_for();page.get_by_role('button',name='Apply to draft').click();page.get_by_role('button',name='Save draft').click();page.get_by_text('Document saved privately.').wait_for();page.screenshot(path=str(OUTPUT/'ascend-v2-letter.png'));page.get_by_role('button',name='Skill roadmap',exact=True).click();page.get_by_label('New goal').fill('Build a REST API project');page.get_by_role('button',name='Add goal',exact=True).click();page.get_by_text('Goal saved.').wait_for();page.get_by_role('checkbox').click();page.get_by_text('1 / 1 completed').wait_for();page.screenshot(path=str(OUTPUT/'ascend-v2-roadmap.png'));assert not errors,errors
 page.set_viewport_size({'width':390,'height':844});page.get_by_role('button',name='Open menu').click();page.get_by_role('button',name='Resume & CV maker',exact=True).click();page.get_by_label('Draft title').wait_for();assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'), 'mobile overflow';page.screenshot(path=str(OUTPUT/'ascend-v2-mobile.png'));b.close();print('Browser flow passed; screenshots saved in',OUTPUT)
