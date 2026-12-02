import io,unittest
from test_api import client,docx_bytes
from docx import Document
from pypdf import PdfReader
class CareerFlow(unittest.TestCase):
 def test_career_workflow(self):
  c=client();other=client();self.assertEqual(c.get('/api/career/documents').status_code,401)
  for cl,email in [(c,'builder@example.test'),(other,'other-builder@example.test')]:
   self.assertEqual(cl.post('/api/signup',json={'name':'Example','email':email,'password':'password123'}).status_code,200)
  d={'title':'Software resume','name':'Alex Example','headline':'Software student','skills':'React, Python, SQL','experience':'Worked on a React dashboard','projects':'Built a REST API','education':'Bachelor of Technology','template':'modern'}
  r=c.post('/api/career/documents',json=d);self.assertEqual(r.status_code,200,r.text);i=r.json()['id'];path='/api/career/documents/'+i
  self.assertEqual(c.put(path,json={**d,'kind':'cv','publications':'Example research project'}).status_code,200)
  self.assertEqual(c.get('/api/career/documents').json()[0]['content']['kind'],'cv')
  self.assertEqual(other.get('/api/career/documents').json(),[])
  for fmt in ('pdf','docx','txt'):
   r=c.get(path+'/export/'+fmt);self.assertEqual(r.status_code,200,r.text[:150]);self.assertIn('attachment',r.headers['content-disposition']);self.assertEqual(other.get(path+'/export/'+fmt).status_code,404)
   if fmt=='pdf':self.assertIn('Alex Example',' '.join(p.extract_text() for p in PdfReader(io.BytesIO(r.content)).pages))
   elif fmt=='docx':self.assertIn('Alex Example',' '.join(p.text for p in Document(io.BytesIO(r.content)).paragraphs))
   else:self.assertIn('Alex Example',r.text)
  self.assertEqual(other.put(path,json=d).status_code,404);self.assertEqual(other.delete(path).status_code,404)
  self.assertEqual(other.post(path+'/analyze').status_code,404)
  a=c.post(path+'/analyze');self.assertEqual(a.status_code,200,a.text);self.assertIn('React',c.get('/api/workspace').json()['resumes'][0]['parsed']['skills'])
  r=c.post('/api/career/rewrite',json={'text':'Worked on a React dashboard','field':'experience'});self.assertEqual(r.status_code,200);self.assertIn('not AI',r.json()['source']);self.assertEqual(r.json()['text'],'Contributed to a React dashboard')
  summary=c.post('/api/career/summary',json={'evidence':'Built a REST API','role':'Software Intern'});self.assertEqual(summary.status_code,200);self.assertIn('Built a REST API',summary.json()['text']);self.assertIn('not AI',summary.json()['source'])
  r=c.post('/api/career/letter',json={'role':'Software Intern','company':'Example','evidence':'Built a REST API'});self.assertEqual(r.status_code,200);self.assertIn('Built a REST API',r.json()['text']);self.assertIn('not AI',r.json()['source'])
  letter=c.post('/api/career/documents',json={'title':'Letter','kind':'letter','letter':r.json()['text']}).json()['id'];self.assertEqual(c.post('/api/career/documents/'+letter+'/analyze').status_code,422)
  self.assertEqual(c.post('/api/career/documents',json={**d,'template':'invalid'}).status_code,422)
  t=c.post('/api/career/tasks',json={'title':'Learn Docker','due':'2027-01-05'});self.assertEqual(t.status_code,200);tid=t.json()['id'];tp='/api/career/tasks/'+tid
  self.assertEqual(other.put(tp,json={'title':'Unauthorized','done':True}).status_code,404);self.assertEqual(c.put(tp,json={'title':'Learn Docker','done':True}).status_code,200);self.assertTrue(c.get('/api/career/tasks').json()[0]['content']['done']);self.assertEqual(other.get('/api/career/tasks').json(),[])
  self.assertEqual(c.delete(tp).status_code,200);self.assertEqual(c.get('/api/career/tasks').json(),[])
  self.assertEqual(c.delete(path).status_code,200);self.assertEqual(c.get(path+'/export/pdf').status_code,404)
