"""Build the four-page BNR team guide in the current directory. Requires ReportLab only."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import HexColor

crest = Path(__file__).resolve().parents[2] / 'site/assets/images/uwi-crestonly-20p.png'
output = Path.cwd() / 'BNR_Guide_v0.2.pdf'
c = Canvas(str(output),pagesize=A4,invariant=1)
c.setTitle('How the BNR Info-Hub works | Team guide and workstation checklist')
c.setAuthor('BNR Refit | Working draft')
W,H=A4
navy,blue,teal,ink='#173958','#216398','#007965','#213947'
ice,mint,line,white='#EAF3FA','#E6F4EF','#BED2DC','#FFFFFF'
site='https://uwi-bnr.github.io/info-hub/'
sha='3574cf6296dc303e36b327397b8be056b8f75653'
source='https://github.com/UWI-BNR/info-hub/blob/'+sha+'/'
setup=source+'site/technical/getting-started/workstation-setup.qmd'
def box(x,y,w,h,color):
    c.setFillColor(HexColor(color))
    c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def label(x,y,s,size=11,color=ink,font='Helvetica',right=False):
    w=c.stringWidth(s,font,size)
    assert w <= (x-39 if right else W-x-38), (s,w)
    c.setFont(font,size)
    c.setFillColor(HexColor(color))
    (c.drawRightString if right else c.drawString)(x,H-y,s)
def bold(x,y,s,size=12,color=navy):
    label(x,y,s,size,color,'Helvetica-Bold')
def paragraph(x,y,w,s,size=11,leading=15,limit=3):
    lines=simpleSplit(s,'Helvetica',size,w)
    assert len(lines)<=limit,(s,lines)
    for i,l in enumerate(lines):
        label(x,y+i*leading,l,size)
def link(x,y,s,url):
    bold(x,y,s,10,blue)
    w=c.stringWidth(s,'Helvetica-Bold',10)
    box(x,y+2,w,.55,blue)
    c.linkURL(url,(x,H-y-4,x+w,H-y+11),relative=0)
def start(page,section,title,intro):
    c.bookmarkPage(str(page))
    c.addOutlineEntry(title,str(page))
    box(42,33,511,1.5,blue)
    bold(42,52,'BARBADOS NATIONAL REGISTRY    /    INFO-HUB',9,blue)
    label(553,52,section,9,blue,'Helvetica-Bold',True)
    bold(42,90,title,23)
    box(42,108,511,61,mint)
    box(42,108,4,61,teal)
    paragraph(56,127,482,intro,11.5,15)
def end(page):
    box(42,795,511,.8,line)
    label(42,812,'BNR Refit   /   Team guide     •     Draft 0.2     •     23 December 2026',9)
    link(385,812,'Source 3574cf6',source+'docs/bnr-refit-project-guiderails.md')
    label(553,812,f'{page} / 4',9,navy,'Helvetica-Bold',True)
    c.showPage()
def stage(n,y,title,details,commands=()):
    box(42,y-15,511,23,ice)
    bold(51,y,f'{n}    {title}',12)
    c.setStrokeColor(HexColor(blue))
    c.rect(529,H-y-1,11,11)
    lines=simpleSplit(details,'Helvetica',11,500)
    paragraph(48,y+25,500,details,11,14,6)
    bottom=y+25+14*len(lines)
    for command in commands:
        assert c.stringWidth(command,'Courier',9.3)<504
        label(48,bottom,command,9.3,blue,'Courier')
        bottom+=13
def appendix_footer():
    link(42,772,'Full workstation instructions',setup)
    link(222,772,'Python setup and recovery',source+'scripts/powershell/setup-bnr-python.md')
    label(553,772,'Tick each stage after checking it.',9,ink,'Helvetica',True)

def stroke(x,y,u,v,color=blue,width=1.5):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(width)
    c.line(x,H-y,u,H-v)
    c.setLineWidth(1)

def arrow(x,y,u,v):
    stroke(x,y,u,v,teal,1.6)
    for d in (-1,1):
        if x==u: stroke(u,v,u+4*d,v-5,teal)
        else: stroke(u,v,u-5,v+4*d,teal)

def icon(x,y,k):
    c.setFillColor(HexColor(ice))
    c.circle(x,H-y,21,stroke=0,fill=1)
    if k==0:
        for i,h in enumerate((10,20,15)):
            box(x-11+i*8,y+10-h,5,h,(blue,teal,blue)[i])
    elif k==1:
        for i in range(4):
            stroke(x-10,y-9+i*6,x+10,y-9+i*6,blue,1.2)
        for i in (-10,-3,10): stroke(x+i,y-9,x+i,y+9,blue,1.2)
    elif k==2:
        c.setStrokeColor(HexColor(blue))
        c.rect(x-8,H-y-11,16,22)
        for i in (-5,0,5): stroke(x-5,y+i,x+5,y+i,teal)
    else:
        bold(x-4.5,y+7,'?',21,blue)

def guide_link(x,y,s,page):
    bold(x,y,s,10,blue)
    c.linkRect('',str(page),(x,H-y-4,x+c.stringWidth(s,'Helvetica-Bold',10),H-y+11),relative=0)

c.bookmarkPage('1')
c.addOutlineEntry('What the Info-Hub does','1')
c.drawImage(str(crest),42,H-85,45,61,mask='auto',preserveAspectRatio=True)
bold(101,46,'The University of the West Indies',12)
bold(101,65,'BARBADOS NATIONAL REGISTRY',10,teal)
label(553,46,'TEAM GUIDE    /    01',9,blue,'Helvetica-Bold',True)
label(553,64,'Draft 0.2    •    December 2026',9,ink,'Helvetica',True)
box(0,100,W,115,navy)
box(42,122,4,70,'#5AD0B0')
bold(60,148,'How the BNR Info-Hub works',26,white)
label(60,171,'The Info-Hub tracks heart attacks, strokes and cardiovascular deaths in Barbados.',12,white)
label(60,188,'The results help teams plan services, target prevention and follow trends over time.',12,white)
bold(42,246,'What can I find on the public site?',17)
link(453,246,'Open the Info-Hub',site)
cvd=site+'surveillance/cvd/'
items=[
    ('Dashboards','How have heart attacks, strokes and deaths changed over time?',
     [('CVD events',cvd+'metrics/burden/'),('CVD deaths',cvd+'metrics/mortality/')]),
    ('Tables and downloads','Where can I find exact figures or get data for my own analysis?',
     [('Public tables',cvd+'tables/'),('Download data',site+'downloads/')]),
    ('Reports and updates','What happened in the latest three months? What does the annual report show?',
     [('Reports and studies',cvd),('Latest updates',site+'news/')]),
    ('Methods and data quality','What do the measures mean, how complete are the data and why are some figures hidden?',
     [('Methods',site+'methods/'),('Data quality',site+'methods/interpretation/data-quality-completeness.html')])]
for i,(name,question,links) in enumerate(items):
    y=276+70*i
    box(42,y-15,511,.6,line)
    icon(65,y+13,i)
    bold(102,y,name,12.5)
    label(102,y+17,question,10.8)
    for j,(title,url) in enumerate(links): link(102+143*j,y+34,title,url)
box(42,537,511,.7,line)
bold(42,566,'How the team produces the figures',17)
paragraph(42,590,507,'The team repeats the same checks each month. Each release records the period covered, the files reviewed and who approved them. This lets the team trace a published figure back to its source.',11.5,15)
for i,(title,sub) in enumerate([('Extract','REDCap records'),('Calculate','Counts and rates'),('Review','Human approval'),('Publish','Approved figures')]):
    x=42+i*132
    box(x,641,115,54,mint if i==2 else ice)
    bold(x+10,663,title,12.5,teal if i==2 else navy)
    label(x+10,681,sub,10)
    if i<3: arrow(x+117,668,x+130,668)
paragraph(42,719,509,'Patient records and review files stay in the private workspace. The website displays approved summaries and never connects to REDCap.',11,15,2)
guide_link(42,771,'02    Follow a monthly release',2)
guide_link(328,771,'03–04    Set up a new laptop',3)
end(1)

start(2,'MONTHLY RELEASES','From a monthly extract to the website',
      'Each month, the analyst selects a completed month authorised for release in Stata’s BNR menu. Stata extracts the records available in REDCap up to that month-end, including records from earlier months.')
bold(42,200,'Two workflows start with a REDCap extract',16)
label(42,220,'Follow each column down. The numbers match the steps in the Stata menu.',11)
for x,title,steps in [
    (42,'CVD events',[
        ('1','Extract event records','Include events from 1 January 2024 to the end of the chosen month.'),
        ('2','Combine with earlier records','Add the fixed historical event data for 2009–2023 and check the combined file.'),
        ('3','Prepare the analysis','Create the datasets Stata needs to calculate the event measures.'),
        ('4','Calculate event measures','Produce counts and rates for heart attacks and strokes.'),
        ('5','Prepare, review and approve','Prepare the public files. Check the results and disclosure risks before recording approval.')]),
    (303,'CVD deaths',[
        ('1','Extract death certificates','Exclude deaths after the cut-off. Keep missing or invalid dates for review.'),
        ('2','Classify the deaths','Assess the evidence for cardiovascular disease on each death certificate.'),
        ('3','Calculate mortality measures','Produce death counts, crude rates and age-standardised rates.'),
        ('4','Prepare and review','Check the proposed figures and all public files for disclosure risks.'),
        ('5','Record approval','An authorised reviewer approves the exact set of files that passed review.')])]:
    box(x,236,250,31,navy)
    bold(x+12,256,title,13,white)
    for i,(num,heading,desc) in enumerate(steps):
        y=270+62*i
        review=i==4 or (i==3 and x==303)
        color=teal if review else blue
        box(x,y,250,59,mint if review else ice)
        if i>0: stroke(x+17,y-4,x+17,y+16,color,1)
        if i<4: stroke(x+17,y+16,x+17,y+59,color,1)
        c.setFillColor(HexColor(color))
        c.circle(x+17,H-y-16,9,fill=1,stroke=0)
        bold(x+14,y+19.5,num,10,white)
        bold(x+34,y+19,heading,11.4,color)
        paragraph(x+34,y+34,210,desc,10.2,11.5,3)
    arrow(x+125,578,x+125,593)
box(42,597,511,62,navy)
bold(54,617,'6    Publish each approved release in Stata',12.5,white)
label(54,635,'Approval alone leaves the results private. Step 6 checks the approved files, creates the official',10.8,white)
label(54,649,'public release and copies it to the website folders. Stop and investigate if a check fails.',10.8,white)
arrow(297,660,297,675)
bold(42,693,'Make the results visible online',14)
paragraph(42,712,508,'Render and inspect the site locally. After the reviewed change merges into main, GitHub builds and deploys the site. Check the live dashboard and open the download for the selected period.',11,14,3)
link(42,772,'Event instructions',site+'technical/common-tasks/release-cvd-event-data.html')
link(179,772,'Mortality instructions',site+'technical/common-tasks/release-mortality-data.html')
link(329,772,'Operations',site+'operations/')
link(439,772,'Technical Manual',site+'technical/')
end(2)

start(3,'APPENDIX    /    WINDOWS    1 OF 2','Set up a new laptop',
      'Use this checklist alongside the linked Technical Manual. Start with licensed Stata, installation rights, GitHub access and permission to use the private workspace. The paths below are examples.')
stage(1,202,'Check the software',
      'Install missing tools only. Check that VS Code, Git, Python 3.13, Quarto and Firefox open for the Windows account that will run BNR. In a new PowerShell window, verify the versions.',
      ['git --version','py -3.13 --version','quarto --version'])
stage(2,323,'Get the public repository',
      r'Create C:\BNR if needed and open PowerShell there. Clone once into an empty location. Confirm that Git shows main and a clean working tree. Run the next commands from the info-hub folder.',
      ['git clone https://github.com/UWI-BNR/info-hub.git',r'Set-Location .\info-hub','git status'])
stage(3,448,'Prepare the separate private workspace',
      'Preview the folders with the first command. Check the location is secure and outside Git before running the second. Restore the three files below from authorised storage, then run the helper again to check that all three are present.',
      [r'$root = "C:\BNR\info-hub-private"',r'.\scripts\powershell\setup-private-workspace.ps1 -PrivateRoot $root -WhatIf',r'.\scripts\powershell\setup-private-workspace.ps1 -PrivateRoot $root'])
box(42,559,511,75,mint)
bold(50,575,'Required files under the private root',10,teal)
for i,file in enumerate(['data/frozen/releases/y2023/m12/bnr-cvd-indiv-full-202312-v02.dta','data/reference/population/wpp2024_brb_population_2010_2035_5y.dta','data/reference/population/who_world_standard_2000_2025.dta']):
    label(50,591+i*14,file,9.6,ink,'Courier')
stage(4,663,'Set the local paths and token file locations',
      'In scripts/stata/config, copy bnr_paths_TEMPLATE.do to bnr_paths_LOCAL.do. Set the repository and private roots and the paths to two separate REDCap token files, one for events and one for mortality. Keep each token alone on one line outside Git. Run the local file in Stata and check the paths using Stage 4 of the manual. Never display a token.')
appendix_footer()
end(3)

start(4,'APPENDIX    /    WINDOWS    2 OF 2','Check the laptop before use',
      'Work from the repository root in PowerShell unless a step names another application. Stop at the first failed check and record its stage. You can verify setup without pulling live data or publishing anything.')
stage(5,201,'Create the BNR Python environment',
      'Build a fresh environment on this laptop. Check that the helper verifies Python 3.13 and the required packages in venv-info-hub. This step leaves the Stata profile unchanged.',
      [r'.\setup-bnr-python.bat -EnvironmentOnly'])
stage(6,300,'Connect Stata to BNR',
      'In Stata, run sysdir and locate PERSONAL. Run the launcher below in PowerShell. Select profile.do in PERSONAL, or enter that filename there if new. The helper backs up an existing profile before editing it. Look for BNR PYTHON SETUP COMPLETED.',
      [r'.\setup-bnr-python.bat'])
stage(7,409,'Preview the site locally',
      'Double-click start-bnr-info-hub-edit.bat in the repository root. Check that VS Code opens and the Info-Hub loads in Firefox. Open the Technical Manual, then close the Quarto preview window.')
stage(8,482,'Verify startup, files and the full site build',
      'Restart Stata. Check that User > BNR appears. Run the following in Stata. Confirm that both Python paths point to the same venv-info-hub interpreter and that all checks succeed.',
      ['python query','display "$BNR_PYTHON_EXE"','python:', 'from redcap import Project', 'print("BNR Python / PyCap check passed")', 'end','confirm file "$BNR_REDCAP_TOKEN_FILE"','confirm file "$BNR_MORT_REDCAP_TOKEN_FILE"'])
paragraph(48,655,500,'Check the private folders and retained files again. In PowerShell, activate the BNR environment and render the site. Inspect the rendered manual and check Git for unexpected or private files.',10.8,14)
for i,cmd in enumerate([r'.\venv-info-hub\Scripts\Activate.ps1','Set-Location site','quarto render','git status']):
    label(48,692+i*13,cmd,9.3,blue,'Courier')
bold(42,748,'Record versions, checks and any failures in local-setup-notes.md outside Git.',11,teal)
appendix_footer()
end(4)
c.save()
print(output)
