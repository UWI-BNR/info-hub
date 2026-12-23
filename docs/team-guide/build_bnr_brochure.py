"""Build the BNR brochure with ReportLab 4 and pypdf 6.
Run from any directory. Uses the repository crest and installed Montserrat and
Open Sans static TTFs. Optional BNR_GUIDE_FONTS points to a folder of TTFs.
ReportLab defaults keep the guide buildable on a machine without these fonts.
"""
import os
from pathlib import Path
from io import BytesIO
from pypdf import PdfReader, PdfWriter, Transformation
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import HexColor

root = Path(__file__).resolve().parents[2]
crest = root / 'site/assets/images/uwi-crestonly-20p.png'
output = Path.cwd() / 'BNR_Brochure_v0.5.pdf'
folders = [Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts',
           Path(os.environ.get('LOCALAPPDATA',''))/'Microsoft/Windows/Fonts',
           Path('/usr/share/fonts/truetype/artifacts/montserrat'),
           Path('/usr/share/fonts/truetype/open-sans')]
if os.getenv('BNR_GUIDE_FONTS'):
    folders.insert(0,Path(os.environ['BNR_GUIDE_FONTS']))

def font(name,files,default):
    for folder in folders:
        for file in files:
            if (folder/file).is_file():
                pdfmetrics.registerFont(TTFont(name,str(folder/file)))
                return name
    print('Using',default,'for',name)
    return default

B=font('Heading',['Montserrat-Bold.ttf','Montserrat_700Bold.ttf'],'Helvetica-Bold')
R=font('Body',['OpenSans-Regular.ttf','OpenSans_400Regular.ttf'],'Helvetica')
W,H=A4
buffer=BytesIO()
c=Canvas(buffer,pagesize=A4,invariant=1)
c.setTitle('The BNR Info-Hub | Cardiovascular health in Barbados')
c.setAuthor('BNR Refit | Team guide')
navy='#112F4B'
ink='#203A4D'
blue='#195F9C'
teal='#007562'
purple='#684295'
rust='#A04619'
white='#FFFFFF'
muted='#486376'
light='#D3E2EC'
ice='#EAF3FC'
mint='#E4F5EF'
lilac='#F1EDF9'
sand='#FFF0E3'
cols=[blue,teal,purple,rust]
pale=[ice,mint,lilac,sand]
web='https://uwi-bnr.github.io/info-hub/'
cvd=web+'surveillance/cvd/'
def rect(x,y,w,h,col):
    c.setFillColor(HexColor(col))
    c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def circle(x,y,r,col):
    c.setFillColor(HexColor(col))
    c.circle(x,H-y,r,stroke=0,fill=1)
def line(x,y,u,v,col=light,w=1):
    c.setLineWidth(w)
    c.setStrokeColor(HexColor(col))
    c.line(x,H-y,u,H-v)
def arrow(x,y,u,v,col=teal):
    line(x,y,u,v,col,1.6)
    for d in (-4,4):
        if x==u: line(u,v,u+d,v-5,col,1.6)
        else: line(u,v,u-5,v+d,col,1.6)
def txt(x,y,s,z=11,col=ink,f=R,align='left',width=None):
    w=c.stringWidth(s,f,z)
    if width and w>width: print('WIDE',page,s,w,width)
    if align=='right': x-=w
    if align=='mid': x-=w/2
    if x<29 or x+w>W-29: print('MARGIN',page,s)
    c.setFillColor(HexColor(col))
    c.setFont(f,z)
    c.drawString(x,H-y,s)
def title(x,y,s,z=14,col=navy,**kw):
    txt(x,y,s,z,col,B,**kw)
def para(x,y,w,s,z=11.1,lead=15.1,col=ink,limit=0):
    lines=simpleSplit(s,R,z,w)
    if limit and len(lines)>limit: print('LONG',page,len(lines),s)
    for i,l in enumerate(lines): txt(x,y+i*lead,l,z,col)
    return y+len(lines)*lead
def link(x,y,s,url,col=blue):
    title(x,y,s,9.5,col)
    w=c.stringWidth(s,B,9.5)
    line(x,y+3,x+w,y+3,col,.65)
    c.linkURL(url,(x,H-y-5,x+w,H-y+11),relative=0)
def icon(k,x,y,r=22):
    color=cols[k]
    circle(x,y,r,pale[k])
    if k==0:
        for i,h in enumerate((12,21,16)): rect(x-11+i*8,y+10-h,5,h,color)
    if k==1:
        for j in (-7,0,7): line(x-11,y+j,x+11,y+j,color,2)
        for j,a in enumerate((5,-5,2)):
            circle(x+a,y-7+j*7,4,color)
            circle(x+a,y-7+j*7,1.4,white)
    if k==2:
        rect(x-9,y-12,18,24,color)
        for i in range(3): rect(x-5,y-6+i*5,10 if i!=2 else 6,2,white)
    if k==3:
        arrow(x,y-11,x,y+5,color)
        line(x-10,y+4,x-10,y+10,color,2)
        line(x+10,y+4,x+10,y+10,color,2)
        line(x-11,y+10,x+11,y+10,color,2)
def begin(n,section,heading,accent=blue):
    global page
    page=n
    c.bookmarkPage(str(n))
    c.addOutlineEntry(heading,str(n))
    if n==1: return
    rect(39,29,517,2,accent)
    title(39,50,'BARBADOS NATIONAL REGISTRY    /    INFO-HUB',8.8,navy)
    title(556,50,section,8.8,accent,align='right')
    title(39,89,heading,21.2,width=518)
def end():
    line(39,796,556,796)
    txt(39,814,'BNR Info-Hub    /    Draft 0.5    /    23 December 2026',8.6,muted)
    txt(459,814,'Source 3574cf6',8.5,muted,align='right')
    title(556,814,f'{page:02}   /   03',9,navy,align='right')
    c.showPage()
hero=root/'site/assets/images/bnr-hero1.jpg'
reports=root/'site/downloads/files/reports/cvd'
begin(1,'','The BNR Info-Hub')
c.drawImage(str(crest),39,H-86,46,62,preserveAspectRatio=True,mask='auto')
title(100,46,'The University of the West Indies',12.6)
title(100,66,'BARBADOS NATIONAL REGISTRY',9.6,teal)
title(556,47,'BNR INFO-HUB',14,blue,align='right')
txt(556,66,'December 2026',9.4,muted,align='right')
# Clip a 27 pt strip from the centre of the original banner at its native aspect ratio.
c.saveState()
clip=c.beginPath()
clip.rect(0,H-125,W,27)
c.clipPath(clip,stroke=0)
h=W*202/1279
c.drawImage(str(hero),0,H-111.5-h/2,W,h)
c.restoreState()
rect(0,125,W,120,navy)
title(39,163,'Cardiovascular health in Barbados',24.5,white,width=517)
para(39,189,515,'How are heart attacks and strokes changing across Barbados? The BNR Info-Hub brings national surveillance data, reports and methods together so you can explore the evidence and use it in your work.',11.7,16.6,white,3)
title(39,280,'Start with your question',17.5)
link(438,279,'Visit the Info-Hub',web)
for i,(heading,body,links) in enumerate([
    ('How much care might people need?',
     'Use event counts to see the volume of heart attacks and strokes over time. Break the figures down by age and sex to help plan services. One person can have more than one event.',
     [('Events dashboard',cvd+'metrics/burden/'),('Public tables',cvd+'tables/')]),
    ('Are rates changing over time?',
     'Use rates to compare years when the population has changed. Age-standardised rates help you see how much of a trend remains after accounting for differences in age structure.',
     [('Deaths dashboard',cvd+'metrics/mortality/'),('Methods and definitions',web+'methods/')]),
    ('What should I take to a meeting?',
     'Start with a one-page briefing. Follow a rolling three-month update for recent patterns, or explore the annual report and special studies for a fuller explanation.',
     [('Reports and updates',cvd),('Latest releases',web+'news/')]),
    ('Can I use the figures in my own work?',
     'Find the release you need in the open data catalogue. Download summary data in CSV or Stata format, with labels and notes to help you interpret the measures and cite the Registry.',
     [('Download data',web+'downloads/')])]):
    y=319+i*115
    line(39,y-19,556,y-19)
    icon(i,64,y+21)
    title(105,y,heading,13.2,cols[i])
    para(105,y+20,449,body,11.1,15.4,limit=4)
    for j,(s,url) in enumerate(links):
        link(105+162*j,y+80,s,url,cols[i])
end()

begin(2,'BEHIND THE FIGURES','Why you can trust the figures',teal)
para(39,119,515,'A figure in a dashboard, a table or a download can be traced back to the release the Registry approved. The same checks apply each time the team updates the data.',11.7,16.5,limit=3)
for i,(heading,body) in enumerate([
    ('Private records stay private','Stata works with records in a restricted workspace. The public website has no direct connection to REDCap.'),
    ('People check the proposed release','An authorised reviewer examines the results and checks every proposed public file for information that could identify someone.'),
    ('Only approved files move to the website','The publication step checks the files against the approved list and stops if a file is missing or has changed.')]):
    y=174+i*72
    col=[blue,teal,purple][i]
    if i<2: line(60,y+31,60,y+103,light,2)
    circle(60,y+31,15,col)
    title(60,y+35,str(i+1),11,white,align='mid')
    rect(88,y,468,64,pale[i])
    title(101,y+20,heading,11.8,col)
    para(101,y+37,445,body,10.4,13.8,limit=2)
title(39,419,'What makes the process reliable?',16.8)
for i,(heading,body) in enumerate([
    ('Consistent calculations','Stata scripts apply the same definitions and checks to each reporting period. The team can repeat the analysis and investigate unexpected changes.'),
    ('Confidentiality across releases','The Registry hides counts from 1 to 5. It also checks whether totals, rates or comparisons with earlier releases could reveal them. An asterisk means the value is withheld, not zero.'),
    ('Methods you can inspect','The Registry explains how it identifies cardiovascular events and deaths, what each measure means and where gaps in the data may affect interpretation.'),
    ('Data that travel with their definitions','The software creates the public datasets and their metadata together. Labels, reporting periods and explanatory notes accompany the figures when you download them.')]):
    y=451+i*78
    icon(i,62,y+17,19)
    title(96,y,heading,12.2,cols[i])
    para(96,y+18,458,body,10.6,14.2,limit=3)
link(39,770,'How the Registry protects confidentiality',web+'methods/interpretation/confidentiality.html',teal)
link(353,770,'Data quality and completeness',web+'methods/interpretation/data-quality-completeness.html')
end()

begin(3,'REPORTS AND UPDATES','Inside the report collection',purple)
para(39,117,516,'Choose a page below to open the full publication on the Info-Hub.',11.6,16)
# Source PDFs, one-based page numbers and public landing pages.
examples=[
    ('annual/2025/bnr_cvd_public_health_update_2025.pdf',1,
     'ONE-PAGE BRIEFING','The year at a glance','Headline figures and long-term trends on a single page for a meeting or briefing.',
     '2025 public health update','briefings/2025/',2),
    ('annual/2025/bnr_cvd_annual_report_2025.pdf',9,
     'ANNUAL REPORT','The longer view','Explore how the pattern of heart attacks and strokes has changed over time, with the methods behind the estimates.',
     '2025 annual CVD report','annual/2025/',0),
    ('studies/case_fatality_2025/bnr_cvd_oneoff_case_fatality_2025.pdf',2,
     'SPECIAL STUDY','The first 30 days','A closer look at deaths within 30 days of a heart attack or stroke in Barbados, covering 2010 to 2025.',
     'Thirty-day case fatality','studies/case_fatality_2025/',1)]
for i,(_,_,tag,name,desc,caption,path,k) in enumerate(examples):
    y=141+184*i
    rect(39,y,517,174,pale[k])
    rect(61,y+13,109,154,light)
    rect(57,y+9,109,154,white)
    title(191,y+28,tag,9,cols[k])
    title(191,y+58,name,16.7,navy)
    para(191,y+81,344,desc,11.2,15.5,limit=4)
    url=cvd+'reports/'+path
    link(191,y+147,caption,url,cols[k])
    c.linkURL(url,(57,H-y-163,166,H-y-9),relative=0)
title(39,720,'Looking for the latest three months?',14.4)
para(39,741,515,'Each rolling update brings together recent cardiovascular events and deaths.',10.8,14.5)
link(39,770,'Browse rolling updates',cvd)
link(373,770,'Explore the June 2026 edition',cvd+'reports/updates/2026-06/')
end()
c.save()

# Use the actual pages as vector thumbnails without carrying over PDF annotations.
writer=PdfWriter(clone_from=PdfReader(buffer))
for i,(file,n,*_) in enumerate(examples):
    src=PdfReader(reports/file).pages[n-1]
    src.pop('/Annots',None)
    scale=min(109/float(src.mediabox.width),154/float(src.mediabox.height))
    writer.pages[2].merge_transformed_page(src,
        Transformation().scale(scale).translate(57,H-304-184*i),expand=False)
writer.add_metadata({'/Title':'The BNR Info-Hub | Cardiovascular health in Barbados',
                     '/Author':'Barbados National Registry','/CreationDate':'D:20261223'})
with output.open('wb') as handle:
    writer.write(handle)
print(output)
