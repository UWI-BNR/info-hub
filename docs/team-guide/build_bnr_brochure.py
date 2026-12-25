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
output = Path.cwd() / 'BNR_Brochure_v0.6.pdf'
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
    txt(39,814,'BNR Info-Hub    /    Draft 0.6    /    23 December 2026',8.6,muted)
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
title(39,161,'A new way to report CVD in Barbados',23.7,white,width=517)
para(39,186,515,'The Barbados National Registry now brings cardiovascular disease (CVD) data, reports and methods together in one public resource. Use the Info-Hub to plan services, track changes in heart attacks and strokes, and brief colleagues.',11.7,16.5,white,3)
title(39,280,'Evidence for planning and policy',17.3)
link(437,279,'Visit the Info-Hub',web)
for i,(heading,body,links) in enumerate([
    ('The latest figures in one place',
     'The dashboards show the latest approved figures for cardiovascular events and deaths. Explore counts by age and sex to see where the burden falls and help plan the services people need.',
     [('Events dashboard',cvd+'metrics/burden/'),('Deaths dashboard',cvd+'metrics/mortality/')]),
    ('A longer view of change',
     'Follow trends across years. Counts show the volume of events. Age-standardised rates help you compare years even as the age profile of Barbados changes.',
     [('Explore the tables',cvd+'tables/'),('How to compare rates',web+'methods/interpretation/counts-percentages-rates.html')]),
    ('Reports for different decisions',
     'Take a one-page briefing to a meeting, follow recent developments in the rolling three-month update or use the annual report to inform longer-term plans. Special studies examine individual priorities in depth.',
     [('Reports and updates',cvd),('Latest releases',web+'news/')]),
    ('Open data and graphics for reuse',
     'Download summary data in CSV or Stata format with the notes needed to interpret them. Save charts from the events dashboard as PNG or SVG files for your own presentations and reports. Please credit the Registry.',
     [('Download data',web+'downloads/'),('Find a chart',cvd+'metrics/burden/')])]):
    y=319+i*115
    line(39,y-19,556,y-19)
    icon(i,64,y+21)
    title(105,y,heading,13.2,cols[i])
    para(105,y+20,449,body,11.1,15.4,limit=4)
    for j,(s,url) in enumerate(links):
        link(105+162*j,y+82,s,url,cols[i])
end()

begin(2,'BEHIND THE FIGURES','Trust in every release',teal)
para(39,119,515,'When a figure informs a decision, the team needs to know where it came from and who checked it. The Registry keeps that evidence with each release.',11.7,16.5,limit=3)
rect(39,166,517,151,navy)
title(55,191,'A RECORD OF EVERY RELEASE',9.8,'#8EE1CE')
for j,(name,body) in enumerate([
    ('Sources','A dated copy of the records fixes the period covered.'),
    ('Approval','A named reviewer checks the figures and the files to be shared.'),
    ('Publication','An automatic check stops publication if a file has changed or is missing.')]):
    y=217+37*j
    circle(62,y-3,4,'#77D7C3')
    title(76,y,name,10.9,white)
    para(170,y,368,body,10.45,13.5,white,2)
title(39,353,'Safeguards behind the statistics',16.8)
for i,(heading,body) in enumerate([
    ('The same checks each month','Automated checks flag problems with dates and data structure. Stata applies consistent rules for counting events and calculating rates, so the team can reproduce a result.'),
    ('Protection across tables and time','Counts of 1 to 5 are withheld. The team also checks whether totals, rates or differences between releases could reveal them. An asterisk marks a withheld figure.'),
    ('Methods open to scrutiny','The Registry explains how it identifies events and deaths, where the evidence is uncertain and how gaps in reporting can affect a trend. Readers can judge which measure suits their decision.'),
    ('Private records stay off the website','The site uses approved summaries and has no direct connection to patient records. Data files and their definitions are produced together so readers can interpret the figures they download.')]):
    y=389+i*91
    icon(i,62,y+19,19)
    title(96,y,heading,12.4,cols[i])
    para(96,y+19,458,body,10.8,14.5,limit=4)
link(39,770,'How the Registry protects confidentiality',web+'methods/interpretation/confidentiality.html',teal)
link(353,770,'Data quality and completeness',web+'methods/interpretation/data-quality-completeness.html')
end()

begin(3,'REPORTS AND UPDATES','Inside the report collection',purple)
para(39,117,516,'Select a preview or an underlined link to open the publication on the Info-Hub.',11.6,16)
# The rolling edition is an interactive page. Its preview uses the actual site
# listing artwork and section headings. The other previews are original PDF pages.
examples=[
    (None,0,'ONLINE   /   ROLLING THREE-MONTH UPDATE','Recent developments',
     'Three months of events and deaths, with monthly detail and a longer trend.',
     'June 2026 update','updates/2026-06/',3),
    ('annual/2025/bnr_cvd_public_health_update_2025.pdf',1,
     'ONE-PAGE BRIEFING','The year at a glance','The headline figures and trends for your next meeting.',
     '2025 public health update','briefings/2025/',2),
    ('annual/2025/bnr_cvd_annual_report_2025.pdf',9,
     'ANNUAL REPORT','The longer view','National trends in heart attacks, strokes and deaths, with the methods behind the estimates.',
     '2025 annual CVD report','annual/2025/',0),
    ('studies/case_fatality_2025/bnr_cvd_oneoff_case_fatality_2025.pdf',2,
     'SPECIAL STUDY','The first 30 days','Deaths within 30 days of a heart attack or stroke in Barbados, 2010 to 2025.',
     'Thirty-day case fatality','studies/case_fatality_2025/',1)]
for i,(file,_,tag,name,desc,caption,path,k) in enumerate(examples):
    y=138+162*i
    rect(39,y,517,153,pale[k])
    rect(61,y+12,96,136,light)
    rect(57,y+8,96,136,white)
    title(178,y+25,tag,9,cols[k])
    title(178,y+53,name,16,navy)
    para(178,y+75,350,desc,11.1,15.5,limit=3)
    url=cvd+'reports/'+path
    link(178,y+131,caption,url,cols[k])
    c.linkURL(url,(57,H-y-144,153,H-y-8),relative=0)
    if not file:
        reef=root/'site/assets/images/listings/listing_reef_shallows.webp'
        c.drawImage(str(reef),57,H-y-62,96,54)
        title(63,y+75,'Rolling CVD update',6.8)
        title(63,y+85,'June 2026',6.3,rust)
        for j,label in enumerate(('Latest month','Last 3 months','Rolling 12-month trend')):
            line(63,y+92+j*15,147,y+92+j*15)
            txt(63,y+102+j*15,label,6.1,blue,B)
end()
c.save()
writer=PdfWriter(clone_from=PdfReader(buffer))
for i,(file,n,*_) in enumerate(examples):
    if not file: continue
    src=PdfReader(reports/file).pages[n-1]
    src.pop('/Annots',None)
    scale=min(96/float(src.mediabox.width),136/float(src.mediabox.height))
    writer.pages[2].merge_transformed_page(src,
        Transformation().scale(scale).translate(57,H-282-162*i),expand=False)
writer.add_metadata({'/Title':'The BNR Info-Hub | A new way to report CVD in Barbados',
                     '/Author':'Barbados National Registry','/CreationDate':'D:20261223'})
with output.open('wb') as handle:
    writer.write(handle)
print(output)
