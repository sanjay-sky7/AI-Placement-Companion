import io, os, tempfile, unittest
from pathlib import Path
from docx import Document
from pypdf import PdfWriter
from fastapi.testclient import TestClient
TMP=tempfile.TemporaryDirectory()
os.environ['PLACEMENT_DB']=str(Path(TMP.name)/'test.sqlite3')
os.environ.pop('AI_API_KEY',None)
from server.app import app,db
H={'X-Workspace-Request':'1'}
def client():return TestClient(app,headers=H)
def docx_bytes():
 d=Document();d.add_paragraph('SKILLS');d.add_paragraph('React, JavaScript, Git, SQL, Python.');d.add_paragraph('PROJECTS');d.add_paragraph('Built a responsive dashboard with React and JavaScript.');b=io.BytesIO();d.save(b);return b.getvalue()
def pdf_bytes():
 # Small text-based PDF with explicit offsets, no external test dependency.
 stream=b'BT /F1 12 Tf 40 700 Td (Skills: React JavaScript Python SQL Git) Tj ET'
 objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',b'<< /Length '+str(len(stream)).encode()+b' >>\nstream\n'+stream+b'\nendstream']
 data=b'%PDF-1.4\n';offsets=[0]
 for i,o in enumerate(objects,1):offsets.append(len(data));data+=f'{i} 0 obj\n'.encode()+o+b'\nendobj\n'
 x=len(data);data+=b'xref\n0 6\n0000000000 65535 f \n'+b''.join(f'{o:010} 00000 n \n'.encode() for o in offsets[1:])+f'trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n{x}\n%%EOF\n'.encode();return data
class Flow(unittest.TestCase):
 def test_full_flow(self):
  c=client();self.assertEqual(c.get('/api/workspace').status_code,401);self.assertEqual(c.post('/api/signup',json={'name':'Example','email':'example@example.com','password':'password123'}).status_code,200)
  self.assertEqual(c.get('/api/workspace').json()['resumes'],[])
  pdf=c.post('/api/resumes',files={'file':('resume.pdf',pdf_bytes())});self.assertEqual(pdf.status_code,200,pdf.text);self.assertIn('React',pdf.json()['parsed']['skills'])
  p=PdfWriter();p.add_blank_page(612,792);b=io.BytesIO();p.write(b);self.assertEqual(c.post('/api/resumes',files={'file':('scan.pdf',b.getvalue())}).status_code,422)
  self.assertEqual(c.post('/api/resumes',files={'file':('oversize.pdf',b'x'*(5*1024*1024+1))}).status_code,413)
  r=c.post('/api/resumes',files={'file':('resume.docx',docx_bytes())});self.assertEqual(r.status_code,200,r.text);rid=r.json()['id']
  j=c.post('/api/jobs',json={'title':'Software Intern','company':'Example','text':'Requirements\n- Develop React and JavaScript applications.\n- 2 years of experience with SQL and Git.\nPreferred\n- Docker and Python.'});self.assertEqual(j.status_code,200);jid=j.json()['id']
  a=c.post('/api/analyses',json={'resume_id':rid,'job_id':jid});self.assertEqual(a.status_code,200);aid=a.json()['id'];self.assertIn('Docker',a.json()['result']['missingPreferred'])
  self.assertEqual(c.post('/api/analyses/'+aid+'/suggestions').status_code,200);s=c.get('/api/workspace').json()['suggestions'][0];self.assertEqual(c.patch('/api/suggestions/'+s['id'],json={'suggested':'Edited text','status':'Pending'}).status_code,200);self.assertEqual(c.get('/api/workspace').json()['suggestions'][0]['suggested'],'Edited text')
  data={'title':'Intern','company':'Example','stage':'Saved'};ap=c.post('/api/applications',json=data);self.assertEqual(ap.status_code,200);i=ap.json()['id'];path='/api/applications/'+i
  self.assertEqual(c.put(path,json={**data,'stage':'Interview'}).status_code,200);self.assertEqual(c.put(path,json=data).status_code,409)
  with db() as conn:conn.execute('UPDATE applications SET stage=? WHERE id=?',('Rejected',i))
  self.assertEqual(len(c.get('/api/workspace').json()['applications'][0]['history']),3);self.assertEqual(c.put(path,json={**data,'stage':'Offer'}).status_code,409)
  iv=c.post('/api/interviews',json={'role':'Software Engineer','kind':'Mixed'});self.assertEqual(iv.status_code,200);self.assertEqual(c.patch('/api/interviews/'+iv.json()['id']+'/answers',json={'index':0,'answer':'Example answer'}).status_code,200);self.assertEqual(c.get('/api/workspace').json()['interviews'][0]['answers']['0'],'Example answer')
  other=client();self.assertEqual(other.post('/api/signup',json={'name':'Other','email':'other@example.com','password':'password123'}).status_code,200);self.assertEqual(other.delete('/api/resumes/'+rid).status_code,404);self.assertEqual(other.get('/api/workspace').json()['resumes'],[]);self.assertEqual(other.post('/api/analyses',json={'resume_id':rid,'job_id':jid}).status_code,404)
  self.assertEqual(c.post('/api/logout').status_code,200);self.assertEqual(c.get('/api/workspace').status_code,401);self.assertEqual(c.post('/api/login',json={'email':'example@example.com','password':'password123'}).status_code,200);self.assertEqual(c.delete('/api/account').status_code,200);self.assertEqual(c.get('/api/workspace').status_code,401)
if __name__=='__main__':unittest.main()
