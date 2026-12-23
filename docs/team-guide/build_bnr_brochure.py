"""Build the BNR brochure with ReportLab 4 and pypdf 6.
Run from any directory. Uses the repository crest and installed Montserrat and
Open Sans static TTFs. Optional BNR_GUIDE_FONTS points to a folder of TTFs.
ReportLab defaults keep the guide buildable on a machine without these fonts.
"""
import os
from pathlib import Path
from io import BytesIO
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import HexColor

root = Path(__file__).resolve().parents[2]
crest = root / 'site/assets/images/uwi-crestonly-20p.png'
output = Path.cwd() / 'BNR_Brochure_v0.4.pdf'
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
    txt(39,814,'BNR Info-Hub    /    Draft 0.4    /    23 December 2026',8.6,muted)
    txt(459,814,'Source 3574cf6',8.5,muted,align='right')
    title(556,814,f'{page:02}   /   04',9,navy,align='right')
    c.showPage()
# The graphic uses the dashboard measures, frozen in the June 2026 report.
# Check every display value. Never replace a missing or protected row with zero.
from csv import DictReader
from decimal import Decimal
from hashlib import sha256

from pypdf import PdfReader, PdfWriter, Transformation

hero=root/'site/assets/images/bnr-hero1.jpg'
update=root/'site/downloads/files/reports/cvd/annual/2025/bnr_cvd_public_health_update_2025.pdf'
data=root/'site/surveillance/cvd/reports/updates/2026-06/data'
if sha256(update.read_bytes()).hexdigest()!='34c6120132d85bba813ac092f850299c248375c78829a60b92f6e42f03a61667':
    raise ValueError('The 2025 update changed. Review the illustration and text before rebuilding.')

def counts(kind,release,expected):
    result={}
    with (data/(kind+'_release.csv')).open(encoding='utf-8-sig', newline='') as f:
        for row in DictReader(f):
            if not (row['period'].startswith('2025_q') and row['release_id']==release
                    and row['event_type']=='all_cvd' and row['sex']==row['age_group']=='all'
                    and row['statistic']=='quarterly_count'):
                continue
            if kind=='event' and row['source_status']!='hospital_registered': continue
            if kind=='mortality' and row['case_definition']!='primary_clear_likely': continue
            q=int(row['period_quarter'])
            if q in result or row['suppression_status']!='none' or row['period_complete']!='1':
                raise ValueError('Unexpected or protected row in '+kind)
            result[q]=Decimal(row['display_value'])
    if result!=dict(enumerate(expected,1)):
        raise ValueError('Recheck published quarterly figures for '+kind)
    return expected

events=counts('event','cvd_2026_06',[241,282,270,230])
deaths=counts('mortality','mort_2026_06',[101,92,84,91])
begin(1,'','Cardiovascular health in Barbados')
c.drawImage(str(crest),39,H-86,46,62,preserveAspectRatio=True,mask='auto')
title(100,46,'The University of the West Indies',12.6)
title(100,66,'BARBADOS NATIONAL REGISTRY',9.6,teal)
title(556,47,'BNR INFO-HUB',14,blue,align='right')
txt(556,65,'December 2026',9.4,muted,align='right')
c.drawImage(str(hero),0,H-207,W,107)
rect(0,207,W,100,navy)
title(39,239,'Cardiovascular health in Barbados',24.5,white,width=517)
para(39,265,515,'The BNR Info-Hub brings together evidence on heart attacks, strokes and cardiovascular deaths. Explore trends, check how the figures were calculated and download the data behind them.',11.6,15.7,white,3)
title(39,340,'A year in the dashboards',17)
title(556,340,'BARBADOS    /    2025',9,teal,align='right')
para(39,362,516,'Choose a period, then explore the figures by age or sex. These examples show quarterly counts for all ages and both sexes.',10.9,14.7,limit=2)
for j,(series,name,accent,bg,tag,path) in enumerate([
    (events,'Hospital-recorded events',blue,ice,'Events dashboard','burden'),
    (deaths,'Cardiovascular deaths',teal,mint,'Deaths dashboard','mortality')]):
    x=39+267*j
    rect(x,397,250,199,bg)
    title(x+13,420,name,12.2,accent)
    for i,(quarter,v) in enumerate(zip(['Jan–Mar','Apr–Jun','Jul–Sep','Oct–Dec'],series)):
        u=x+38+57*i
        h=v*.338
        rect(u-15,544-h,30,h,accent)
        title(u,537-h,str(v),10.3,accent,align='mid')
        txt(u,560,quarter,8.5,ink,R,'mid')
    line(x+10,544,x+240,544,muted,.7)
    link(x+14,582,tag,cvd+'metrics/'+path+'/',accent)
para(39,614,517,'Both charts use the same scale. Deaths follow the Registry’s primary definition. The deaths chart covers all qualifying deaths, including those outside hospital.',9.4,13,muted,2)
line(39,654,556,654)
for x,k,name,desc,url in [
    (39,2,'Read the reports','See how the year compares with earlier years.',cvd),
    (305,3,'Reuse the data','Get CSV and Stata files with labels and notes.',web+'downloads/')]:
    icon(k,x+20,696,20)
    link(x+51,683,name,url,cols[k])
    para(x+51,705,193,desc,10.3,14,limit=3)
link(39,766,'Visit the Info-Hub',web)
txt(556,766,'Chart source: BNR releases cvd_2026_06 and mort_2026_06',8.6,muted,R,'right')
end()

begin(2,'BEHIND THE FIGURES','Why two event counts can both be right',teal)
para(39,119,514,'The hospital count and the national estimate answer different questions. The difference matters when a team uses the figures to plan services for Barbados.',11.6,16,limit=3)
for x,color,bg,n,sub,desc in [
    (39,blue,ice,'1,023','Hospital-recorded events','How many heart attacks and strokes did the Registry identify in hospital records in 2025?'),
    (305,teal,mint,'1,118','Estimated national events','How many events does the Registry estimate occurred across Barbados in 2025, including those missed by hospital records?')]:
    rect(x,171,251,164,bg)
    title(x+15,219,n,36,color)
    title(x+15,244,sub,12,color)
    para(x+15,267,221,desc,10.7,14.6,limit=5)
para(39,361,517,'The primary national estimate also draws on death certificates with clear or likely cardiovascular evidence. It allows for overlap with hospital records, so the two headline figures should never be added together.',11,15,limit=4)
link(39,425,'Explore the definitions',web+'methods/')
link(292,425,'Read the 2025 annual report',cvd+'reports/annual/2025/',teal)
line(39,447,556,447)
title(39,478,'How private records become public statistics',15.7)
for i,(name,a,b,color) in enumerate([
    ('PRIVATE','REDCap records','Stata calculations',navy),('HUMAN REVIEW','Check the figures','Approve exact files',teal),('PUBLIC','Summary data','Reports and charts',blue)]):
    x=39+i*180
    rect(x,497,157,76,color)
    title(x+11,518,name,9.1,white)
    txt(x+11,542,a,10.8,white)
    txt(x+11,558,b,10.8,white)
    if i<2: arrow(x+159,535,x+177,535)
for i,(name,desc) in enumerate([
    ('Repeatable calculations','Stata runs the same checks and calculations for each release. The team can trace a figure to its reporting period and approved files.'),
    ('Protection across releases','Counts of 1 to 5 are hidden. Related totals, rates and changes over time are also withheld if they could reveal a protected value. An asterisk does not mean zero.'),
    ('Open data with context','Code creates the summary datasets and metadata together. The website lists the downloads and uses the approved figures without connecting to patient records.')]):
    y=604+i*65
    icon([0,1,3][i],59,y+10,18)
    title(92,y,name,11.9,[blue,teal,rust][i])
    para(92,y+16,461,desc,10.2,13.1,limit=3)
end()

begin(3,'THE MONTHLY RELEASE','From a monthly extract to the website')
para(39,118,514,'Once a month has ended, the analyst chooses the authorised year and month in the Stata BNR menu. Each extract includes earlier records available in REDCap up to that cut-off. Use the same period throughout each workflow.',11.3,15.7,limit=3)
for x,name,steps in [
    (39,'CVD events',[
    ('Extract event records','Select events from 1 January 2024 through the chosen month-end.'),
    ('Add the historical records','Combine the extract with the fixed 2009–2023 event history. Check dates and totals.'),
    ('Prepare the analysis','Create the datasets needed to calculate the event measures.'),
    ('Calculate the measures','Produce counts and rates for heart attacks and strokes.'),
    ('Prepare, review and approve','Check results and disclosure risks in the proposed files. Record approval only when the checks pass.')]),
    (304,'CVD deaths',[
    ('Extract death certificates','Exclude deaths after the cut-off. Keep missing or invalid dates for review.'),
    ('Classify deaths','Assess the evidence for cardiovascular disease on each death certificate.'),
    ('Calculate the measures','Produce death counts, crude rates and age-standardised rates.'),
    ('Prepare and review','Check the proposed figures and every public file for disclosure risks.'),
    ('Record approval','An authorised reviewer approves the exact files that passed the checks.')])]:
    rect(x,179,252,35,navy)
    title(x+12,202,name,14,white)
    for i,(head,body) in enumerate(steps):
        y=217+i*66
        review=i==4 or (i==3 and x==304)
        col=teal if review else blue
        rect(x,y,252,63,mint if review else ice)
        if i>0: line(x+17,y-4,x+17,y+16,col)
        if i<4: line(x+17,y+16,x+17,y+63,col)
        circle(x+17,y+16,9,col)
        title(x+17,y+19.5,str(i+1),9.5,white,align='mid')
        title(x+34,y+19,head,10.9,col,width=213)
        para(x+34,y+34,211,body,9.9,12.7,limit=3)
    arrow(x+126,546,x+126,563)
rect(39,566,517,73,navy)
title(53,588,'6    Publish each approved release in Stata',13.1,white)
para(53,608,488,'Approval alone leaves the results private. Step 6 checks each approved package, creates the official public release and copies it to the website folders.',10.9,14.5,white,2)
arrow(297,641,297,658)
title(39,680,'Make the results visible online',15)
para(39,701,514,'The publisher builds and checks the site locally. Once the reviewed change merges into the main branch, GitHub builds and deploys the site. Check the live dashboards, tables and downloads for the correct period.',10.9,14.8,limit=3)
rect(39,748,517,33,sand)
title(50,769,'If a check fails, stop. Correct the source and repeat the affected steps.',10.6,rust)
end()

begin(4,'REPORTS AND UPDATES','A report for each decision',purple)
para(39,117,515,'Use the rolling update for a recent snapshot, the annual report for longer trends and a special study for a focused question.',11.7,16,limit=2)
rect(39,170,517,364,lilac)
rect(58,192,230,325,'#D6CDE5')
rect(54,187,230,325,white)
title(304,204,'FROM THE 2025 REPORT',9.4,purple)
title(304,237,'A briefing in one page',14.7,navy)
para(304,260,234,'For a meeting, take the one-page public health update. It reproduces the final page of the annual report, with the same estimates and trend charts.',10.8,15,limit=6)
title(304,371,'368',31,teal)
title(304,392,'cardiovascular deaths',12,teal)
para(304,413,232,'The primary death count for Barbados in 2025. The report also shows how age-standardised rates changed between 2010 and 2025.',10.3,14,limit=5)
link(304,493,'Open the full-size briefing',cvd+'reports/briefings/2025/',purple)
c.linkURL(cvd+'reports/briefings/2025/',(54,H-512,284,H-187),relative=0)
title(39,569,'What changed recently?',15.5,blue)
para(39,590,516,'Each rolling update covers three months. The team saves the exact event and mortality releases used for that edition. Earlier reports keep their original figures when the dashboards move on.',10.9,14.8,limit=3)
link(39,645,'Explore the June 2026 update',cvd+'reports/updates/2026-06/')
line(39,664,556,664)
title(39,692,'What happens after a heart attack or stroke?',15,teal)
para(39,714,516,'The Registry’s special study examines deaths within 30 days of a heart attack or stroke between 2010 and 2025. The report and its supporting data are available together.',10.9,14.8,limit=3)
link(39,770,'Read the 30-day case-fatality study',cvd+'reports/studies/case_fatality_2025/',teal)
link(382,770,'Browse all reports',cvd)
end()
c.save()

# Place the original approved page at reduced size. No rasterisation or edits.
writer=PdfWriter(clone_from=PdfReader(buffer))
brief=PdfReader(update)
scale=229/float(brief.pages[0].mediabox.width)
writer.pages[3].merge_transformed_page(brief.pages[0],
    Transformation().scale(scale).translate(54,H-512),expand=False)
with output.open('wb') as handle:
    writer.write(handle)
print(output)
