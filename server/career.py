"""Private career document and learning workspace routes."""
import io, json, re, os
from xml.sax.saxutils import escape
from pathlib import Path
from fastapi import Request, HTTPException, Response
from pydantic import BaseModel, Field
from typing import Literal
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

FIELDS=['summary','skills','experience','projects','education','certifications','achievements','publications','languages']
LABELS={k:k.title() for k in FIELDS}
COLORS={'classic':'#17243b','modern':'#116f69','executive':'#54418a'}
class CareerDoc(BaseModel):
    title:str=Field(default='Untitled resume',min_length=1,max_length=160)
    kind:Literal['resume','cv','letter']='resume'
    template:Literal['classic','modern','executive']='classic'
    name:str=Field(default='',max_length=160)
    headline:str=Field(default='',max_length=160)
    contact:str=Field(default='',max_length=500)
    summary:str=Field(default='',max_length=6000)
    skills:str=Field(default='',max_length=6000)
    experience:str=Field(default='',max_length=12000)
    projects:str=Field(default='',max_length=12000)
    education:str=Field(default='',max_length=6000)
    certifications:str=Field(default='',max_length=6000)
    achievements:str=Field(default='',max_length=6000)
    publications:str=Field(default='',max_length=6000)
    languages:str=Field(default='',max_length=6000)
    company:str=Field(default='',max_length=160)
    role:str=Field(default='',max_length=160)
    letter:str=Field(default='',max_length=12000)
class Rewrite(BaseModel):
    text:str=Field(min_length=1,max_length=6000)
    field:Literal['summary','experience','projects','letter','achievements']
    role:str=Field(default='',max_length=160)
class SummaryDraft(BaseModel):
    evidence:str=Field(min_length=1,max_length=6000)
    role:str=Field(default='',max_length=160)
class Letter(BaseModel):
    role:str=Field(min_length=1,max_length=160)
    company:str=Field(min_length=1,max_length=160)
    evidence:str=Field(min_length=1,max_length=6000)
class Task(BaseModel):
    title:str=Field(min_length=1,max_length=200)
    notes:str=Field(default='',max_length=3000)
    due:str=Field(default='',max_length=10)
    done:bool=False

def blocks(d):
    if d['kind']=='letter':
        return [('Application for '+d['role'] if d['role'] else 'Cover letter',d['company']),('',d['letter'])]
    order=['summary','education','publications','projects','experience','skills','certifications','achievements','languages'] if d['kind']=='cv' else FIELDS
    return [(LABELS[k],d[k]) for k in order if d[k].strip()]
def plain(d):
    return '\n'.join([d['name'],d['headline'],d['contact']]+[f'{title.upper()}\n{body}' for title,body in blocks(d) if body])
def pdf(d):
    b=io.BytesIO();color=COLORS[d['template']];font='Helvetica';bold='Helvetica-Bold'
    candidates=[('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),('C:/Windows/Fonts/arial.ttf','C:/Windows/Fonts/arialbd.ttf')]
    for regular,strong in candidates:
        if Path(regular).exists() and Path(strong).exists():
            pdfmetrics.registerFont(TTFont('AscendRegular',regular));pdfmetrics.registerFont(TTFont('AscendBold',strong));font,bold='AscendRegular','AscendBold';break
    heading=ParagraphStyle('heading',fontName=bold,fontSize=11 if d['template']=='modern' else 10,leading=14,textColor=HexColor(color),spaceBefore=15 if d['template']=='executive' else 12,spaceAfter=4,keepWithNext=True)
    normal=ParagraphStyle('body',fontName=font,fontSize=9.5,leading=14,textColor=HexColor('#263142'),spaceAfter=4,splitLongWords=True)
    name=ParagraphStyle('name',fontName=bold,fontSize=27 if d['template']=='modern' else 24,leading=32,textColor=HexColor(color),spaceAfter=5,alignment=1 if d['template']=='executive' else 0)
    story=[]
    for val,sty in [(d['name'] or 'Your name',name),(d['headline'],heading),(d['contact'],normal)]:
        if val:story.append(Paragraph(escape(val).replace('\n','<br/>'),sty))
    for title,body in blocks(d):
        if title:story.append(Paragraph(escape(title.upper()),heading))
        for line in body.splitlines():
            story.append(Paragraph(escape(line),normal) if line.strip() else Spacer(1,5))
    SimpleDocTemplate(b,pagesize=A4,rightMargin=42,leftMargin=42,topMargin=42,bottomMargin=42,title=d['title']).build(story)
    return b.getvalue()
def word(d):
    doc=Document();sec=doc.sections[0];sec.top_margin=sec.bottom_margin=Inches(.65);sec.left_margin=sec.right_margin=Inches(.65)
    style=doc.styles['Normal'];style.font.name='Calibri';style.font.size=Pt(11);style.paragraph_format.space_after=Pt(4)
    color=RGBColor.from_string(COLORS[d['template']][1:]);h=doc.styles['Heading 1'];h.font.name='Calibri';h.font.size=Pt(12);h.font.color.rgb=color
    p=doc.add_paragraph();r=p.add_run(d['name'] or 'Your name');r.bold=True;r.font.size=Pt(28 if d['template']=='modern' else 24);r.font.color.rgb=color
    if d['template']=='executive':p.alignment=1
    for line in (d['headline'],d['contact']):
        if line:doc.add_paragraph(line)
    for title,body in blocks(d):
        if title:doc.add_heading(title,1)
        for line in body.splitlines():doc.add_paragraph(line)
    b=io.BytesIO();doc.save(b);return b.getvalue()

def register(app,db,user,own,record,uid,now,engine,ai_json,throttle):
    with db() as c:c.executescript('''CREATE TABLE IF NOT EXISTS career_docs(id TEXT PRIMARY KEY,user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,content TEXT NOT NULL,created TEXT NOT NULL,updated TEXT NOT NULL); CREATE TABLE IF NOT EXISTS career_tasks(id TEXT PRIMARY KEY,user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,content TEXT NOT NULL,created TEXT NOT NULL,updated TEXT NOT NULL); CREATE INDEX IF NOT EXISTS career_docs_owner ON career_docs(user_id); CREATE INDEX IF NOT EXISTS career_tasks_owner ON career_tasks(user_id);''')
    def list_records(req,table):
        u=user(req)['id']
        with db() as c:return [record(r,('content',)) for r in c.execute(f'SELECT * FROM {table} WHERE user_id=? ORDER BY updated DESC',(u,))]
    def save(req,table,d,i=None):
        u=user(req)['id'];content=d.model_dump_json();t=now()
        with db() as c:
            if i:own(c,table,i,u);c.execute(f'UPDATE {table} SET content=?,updated=? WHERE id=? AND user_id=?',(content,t,i,u))
            else:i=uid();c.execute(f'INSERT INTO {table} VALUES(?,?,?,?,?)',(i,u,content,t,t))
        return {'id':i}
    @app.get('/api/career/documents')
    def docs(req:Request):return list_records(req,'career_docs')
    @app.post('/api/career/documents')
    def add(d:CareerDoc,req:Request):return save(req,'career_docs',d)
    @app.put('/api/career/documents/{i}')
    def edit(i:str,d:CareerDoc,req:Request):return save(req,'career_docs',d,i)
    @app.delete('/api/career/documents/{i}')
    def remove(i:str,req:Request):
        u=user(req)['id']
        with db() as c:own(c,'career_docs',i,u);c.execute('DELETE FROM career_docs WHERE id=? AND user_id=?',(i,u))
        return {'ok':True}
    @app.get('/api/career/documents/{i}/export/{fmt}')
    def export(i:str,fmt:Literal['pdf','docx','txt'],req:Request):
        u=user(req)['id']
        with db() as c:d=json.loads(own(c,'career_docs',i,u)['content'])
        raw,media=(pdf(d),'application/pdf') if fmt=='pdf' else (word(d),'application/vnd.openxmlformats-officedocument.wordprocessingml.document') if fmt=='docx' else (plain(d).encode(),'text/plain; charset=utf-8')
        name=re.sub(r'[^a-zA-Z0-9_-]+','-',d['title']).strip('-')[:80] or 'ascend-document'
        return Response(raw,media_type=media,headers={'Content-Disposition':f'attachment; filename="{name}.{fmt}"'})
    @app.post('/api/career/documents/{i}/analyze')
    def to_resume(i:str,req:Request):
        u=user(req)['id']
        with db() as c:d=json.loads(own(c,'career_docs',i,u)['content'])
        if d['kind']=='letter':raise HTTPException(422,'Cover letters cannot be used as resumes')
        text=plain(d).strip()
        if len(text)<30:raise HTTPException(422,'Add more resume evidence first')
        rid=uid();parsed=engine('resume',text=text)
        with db() as c:c.execute('INSERT INTO resumes VALUES(?,?,?,?,?,?)',(rid,u,d['title']+'.txt',text,json.dumps(parsed),now()))
        return {'id':rid}
    def redact(s):return re.sub(r'\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b|(?<!\w)\+?\d[\d ()-]{8,}\d(?!\w)','[redacted]',s)
    @app.post('/api/career/rewrite')
    def rewrite(d:Rewrite,req:Request):
        u=user(req)['id'];throttle('ai:'+u,15,300)
        a=ai_json('Improve clarity and grammar of the supplied career text, preserving every factual claim, no new claims. Return {"text":"..."}. Data: '+json.dumps({'field':d.field,'text':redact(d.text),'role':d.role}))
        if a is not None:
            if not isinstance(a,dict) or not isinstance(a.get('text'),str) or not a['text'].strip() or len(a['text'])>6000:raise HTTPException(502,'AI returned an invalid rewrite')
            return {'text':a['text'],'source':'AI'}
        s=re.sub(r'(?im)^(\s*[-•]?\s*)(worked on|helped with|responsible for)\s+',lambda m:m[1]+{'worked on':'Contributed to ','helped with':'Supported ','responsible for':'Handled '}[m[2].lower()],d.text)
        return {'text':'\n'.join(re.sub(r'[ \t]+',' ',l).strip() for l in s.splitlines()).strip(),'source':'Template edit (not AI)'}
    @app.post('/api/career/summary')
    def summary(d:SummaryDraft,req:Request):
        u=user(req)['id'];throttle('ai:'+u,15,300)
        a=ai_json('Write a concise professional resume summary based only on the supplied evidence. Target role is an aspiration, not an existing title. Do not invent or infer achievements. Return {\"text\":\"...\"}. Data: '+json.dumps({'evidence':redact(d.evidence),'target_role':d.role}))
        if a is not None:
            if not isinstance(a,dict) or not isinstance(a.get('text'),str) or not a['text'].strip() or len(a['text'])>6000:raise HTTPException(502,'AI returned an invalid summary')
            return {'text':a['text'],'source':'AI'}
        return {'text':('Interested in '+d.role+'. ' if d.role else '')+'Relevant background: '+d.evidence.strip(),'source':'Template draft (not AI)'}
    @app.post('/api/career/letter')
    def letter(d:Letter,req:Request):
        u=user(req)['id'];throttle('ai:'+u,15,300)
        a=ai_json('Draft a short cover letter using only the provided evidence. No invented experience or metrics. Return {"text":"..."}. Data: '+json.dumps({'role':d.role,'company':d.company,'evidence':redact(d.evidence)}))
        if a is not None:
            if not isinstance(a,dict) or not isinstance(a.get('text'),str) or not a['text'].strip() or len(a['text'])>12000:raise HTTPException(502,'AI returned an invalid letter')
            return {'text':a['text'],'source':'AI'}
        return {'text':f'Dear Hiring Team,\n\nI am writing to express my interest in the {d.role} position at {d.company}.\n\nMy relevant background includes:\n{d.evidence.strip()}\n\nI would welcome the opportunity to discuss how my background relates to the role. Thank you for considering my application.\n\nSincerely,','source':'Template draft (not AI)'}
    @app.get('/api/career/tasks')
    def tasks(req:Request):return list_records(req,'career_tasks')
    @app.post('/api/career/tasks')
    def add_task(d:Task,req:Request):return save(req,'career_tasks',d)
    @app.put('/api/career/tasks/{i}')
    def edit_task(i:str,d:Task,req:Request):return save(req,'career_tasks',d,i)
    @app.delete('/api/career/tasks/{i}')
    def remove_task(i:str,req:Request):
        u=user(req)['id']
        with db() as c:own(c,'career_tasks',i,u);c.execute('DELETE FROM career_tasks WHERE id=? AND user_id=?',(i,u))
        return {'ok':True}
