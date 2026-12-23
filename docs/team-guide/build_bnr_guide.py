"""Build the BNR guide in the current folder with ReportLab 4.
Run from any directory. Uses the repository crest and installed Montserrat and
Open Sans static TTFs. Optional BNR_GUIDE_FONTS points to a folder of TTFs.
ReportLab defaults keep the guide buildable on a machine without these fonts.
"""
import os
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import HexColor

root = Path(__file__).resolve().parents[2]
crest = root / 'site/assets/images/uwi-crestonly-20p.png'
output = Path.cwd() / 'BNR_Guide_v0.3.pdf'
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
c=Canvas(str(output),pagesize=A4,invariant=1)
c.setTitle('The BNR Info-Hub | A guide for the Barbados National Registry')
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
def jump(x,y,s,n):
    title(x,y,s,9.5,blue)
    c.linkRect('',str(n),(x,H-y-5,x+c.stringWidth(s,B,9.5),H-y+12),relative=0)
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
    txt(39,814,'BNR team guide    /    Draft 0.3    /    23 December 2026',8.6,muted)
    txt(459,814,'Source 3574cf6',8.5,muted,align='right')
    title(556,814,f'{page:02}   /   10',9,navy,align='right')
    c.showPage()
def note(y,heading,body,k=1):
    lines=simpleSplit(body,R,10.9,484)
    height=47+len(lines)*14.6
    rect(39,y,517,height,pale[k])
    rect(39,y,4,height,cols[k])
    title(54,y+21,heading,12,cols[k])
    para(54,y+40,484,body,10.9,14.6)
    return y+height

begin(1,'','The BNR Info-Hub')
c.drawImage(str(crest),39,H-87,46,63,preserveAspectRatio=True,mask='auto')
title(100,47,'The University of the West Indies',12.6)
title(100,67,'BARBADOS NATIONAL REGISTRY',9.6,teal)
title(556,47,'TEAM GUIDE',9.5,blue,align='right')
txt(556,66,'December 2026',9.5,muted,align='right')
rect(0,103,W,151,navy)
rect(39,125,4,105,'#50D6B9')
title(58,141,'CARDIOVASCULAR HEALTH IN BARBADOS',10,'#93E8D5')
title(58,180,'The BNR Info-Hub',32,white)
para(58,205,489,'How often do heart attacks and strokes occur? Who is most affected? The Info-Hub brings the evidence together so teams can plan services, target prevention and track change over time.',11.8,16,white,3)
title(39,288,'Explore the public site',18)
link(448,287,'Open the Info-Hub',web)
items=[
('Compare events and deaths','Two dashboards let you explore heart attacks, strokes and cardiovascular deaths over time. Compare age groups or look at patterns among women and men. Use the tables to find exact values.',
 [('Events dashboard',cvd+'metrics/burden/'),('Deaths dashboard',cvd+'metrics/mortality/'),('Tables',cvd+'tables/')]),
('Understand what a figure means','The public methods explain how the Registry defines an event, calculates a rate and checks completeness. Readers can see why some figures are withheld and how that affects interpretation.',
 [('Methods and definitions',web+'methods/')]),
('Follow the latest results','A rolling update covers the most recent three months. Annual reports put those months in context. Special studies take a closer look at questions such as survival after a heart attack or stroke.',
 [('Reports and updates',cvd),('Latest releases',web+'news/')]),
('Download and reuse the evidence','Search the open catalogue by topic or period. Each surveillance download includes summary data in CSV and Stata formats, with notes describing the measures so others can use and cite them.',
 [('Data downloads',web+'downloads/')])]
for k,(heading,body,links) in enumerate(items):
    y=321+k*107
    line(39,y-17,556,y-17)
    icon(k,66,y+20)
    title(104,y,heading,13.7,cols[k])
    para(104,y+19,451,body,10.7,14.4,limit=4)
    for j,(name,url) in enumerate(links): link(104+144*j,y+72,name,url,cols[k])
line(39,739,556,739)
jump(39,767,'02   Behind the site',2)
jump(180,767,'03   Monthly release',3)
jump(324,767,'04   Reports',4)
jump(425,767,'05   Laptop setup',5)
end()

begin(2,'INSIDE THE INFO-HUB','How the team builds trust in the figures',teal)
para(39,119,515,'The website has no connection to patient records. Stata automates the calculations in a private workspace. Registry staff decide which summaries are accurate, safe and ready to share.',11.7,16.2,limit=3)
for i,(name,a,b,color) in enumerate([
    ('PRIVATE','REDCap records','Stata analysis',navy),('HUMAN REVIEW','Check the figures','Approve exact files',teal),('PUBLIC','Summary data','Reports and charts',blue)]):
    x=39+i*180
    rect(x,178,157,85,color)
    title(x+12,199,name,9.3,white)
    txt(x+12,225,a,11.2,white)
    txt(x+12,242,b,11.2,white)
    if i<2: arrow(x+160,220,x+177,220)
title(39,297,'What happens at each release',16)
for i,(head,body) in enumerate([
    ('Runs the same calculations each month','The analyst selects a completed month in the Stata menu. Scripts extract the available records, check dates and fields, then produce counts and rates. Private logs record what ran and what needs attention.'),
    ('Protects people across tables and releases','The rules hide counts from 1 to 5. They also protect related totals, percentages, rates or changes between releases if a reader could use them to recover a hidden value. A reviewer checks the full set of proposed public files.'),
    ('Keeps a record of what was approved','Each release has an identifier, a reporting period and a list of files. Approval applies to those exact files. Before copying them, the publication step checks that nothing is missing or has changed.'),
    ('Generates data and documentation together','The code packages approved statistics with metadata that explain the fields, units and reporting period. The download catalogue updates from these release details. Dashboards and tables draw on the same approved figures.')]):
    y=332+i*93
    icon(i,64,y+17,20)
    title(99,y,head,12.8,cols[i])
    para(99,y+19,456,body,10.6,14.2,limit=4)
note(692,'Why more than one figure may be hidden','If the total and one group were visible, subtraction could reveal the other group’s small count. The team may hide a second value to prevent this. An asterisk means the figure is withheld. It does not mean zero.',1)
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

begin(4,'REPORTS AND UPDATES','Which report answers my question?',purple)
para(39,119,514,'A short update, an annual review and a focused study serve different purposes. Start with the question, then choose the period and level of detail you need.',11.7,16.2,limit=3)
title(39,187,'What has happened recently?',16,blue)
title(39,208,'ROLLING THREE-MONTH UPDATE',9.5,blue)
para(39,230,517,'Each month the team can build an online update from the approved event and death releases. The report keeps a copy of both source files, so a later refresh of the dashboards leaves the earlier report intact.',11,15,limit=3)
rect(39,279,517,100,ice)
title(53,300,'How the three-month window moves',11.5,blue)
for i,m in enumerate(['Jan','Feb','Mar','Apr']):
    title(247+80*i,317,m,9.6,blue,align='mid')
for j,name in enumerate(['March update','April update']):
    txt(53,339+j*24,name,10.5)
    for i in range(4):
        rect(210+i*80,325+j*24,74,18,(blue if not j else teal) if j<=i<=j+2 else white)
        if j<=i<=j+2: title(247+80*i,338+j*24,['Jan','Feb','Mar','Apr'][i],9,white,align='mid')
para(39,399,517,'Because the source releases already have approval, this update needs no second approval. The team still checks the report and deploys the website.',10.7,14.5,limit=2)
line(39,432,556,432)
title(39,460,'How does the year compare?',16,teal)
title(39,481,'ANNUAL CVD REPORT AND ONE-PAGE UPDATE',9.5,teal)
para(39,503,515,'The annual report brings together event and death trends and examines a topic in depth. For a meeting or briefing, use the one-page update. It is the final page of the report, extracted as a separate PDF. The team reviews and approves both together.',11,15,limit=4)
line(39,567,556,567)
title(39,595,'What happens after a heart attack or stroke?',15.6,purple)
title(39,616,'SPECIAL STUDIES',9.5,purple)
para(39,638,517,'The Registry’s case-fatality study asks how many people died within 30 days of an event. The analyst chooses the methods for that question. The team then prepares, approves and publishes the finished report. An accompanying data download lets readers explore the results.',11,15,limit=4)
link(39,719,'Browse reports and updates',cvd)
link(279,719,'Find the case-fatality data',web+'downloads/')
line(39,743,556,743)
jump(39,769,'Continue to the Windows installation guide   /   05',5)
end()
# Installation steps. Every code line must fit on one printed line.
def setup(n,section,heading,intro):
    global y
    begin(n,'WINDOWS SETUP    /    '+section,heading,teal)
    y=para(39,118,514,intro,11.2,15.4)+16

def step(n,head,body=''):
    global y
    y+=6
    circle(51,y-4,11,teal)
    title(51,y-.5,str(n),9.7,white,align='mid')
    title(72,y,head,12.7,navy,width=485)
    y+=20
    if body: prose(body)

def prose(body):
    global y
    y=para(72,y,482,body,10.7,14.4)+8

def commands(lines,where='WINDOWS POWERSHELL'):
    global y
    lines=lines.splitlines()
    color={'STATA COMMAND':purple,'EDIT IN VS CODE':rust,'PRIVATE FILES':teal}.get(where,blue)
    size=min(10.2,464/(.6*max(map(len,lines))))
    if size<9: print('SMALL',page,size)
    rect(72,y-8,484,29+len(lines)*13.1,'#F0F5F9')
    rect(72,y-8,2.6,29+len(lines)*13.1,color)
    title(82,y+5,where,8.2,color)
    y+=21
    for l in lines:
        txt(82,y,l,size,navy,'Courier',width=466)
        y+=13.1
    y+=17

def finish(head,body,k=1):
    top=779-47-len(simpleSplit(body,R,10.9,484))*14.6
    if top < y-5: raise ValueError(f"Check spacing on page {page}")
    note(top,head,body,k)
    end()

setup(5,'STAGE 1','Start with a Windows laptop',
      'This walkthrough assumes you already use Stata. You can paste the commands exactly as shown when using the example folders. You do not need to write Python code.')
step(1,'Check your computer and access',
     'Use your usual Windows account on a 64-bit Windows 11 laptop. Open Stata and type about in its Command box. Press Enter. The current BNR settings file specifies Stata 19. If yours is older, check with the BNR lead before continuing.')
prose('Ask your BNR lead for GitHub access, the approved private folder location, three retained data files and secure access to the two REDCap token files. Ask IT to confirm you can install software. Keep all private material out of email and chat.')
step(2,'Open Windows PowerShell',
     'Click Start, type Windows PowerShell and open the standard app. A line beginning with PS shows where you are. Copy only the command below. Click inside the window, paste with Ctrl+V or right-click, then press Enter.')
commands('winget --version')
prose('A version number means the Windows installer is ready. If Windows cannot find winget, ask IT to install or update App Installer before you continue.')
step(3,'Install the missing programs',
     'Use Start to check which programs are already installed. Run only the lines you need, one at a time. Wait for the PS prompt to return after each. If Windows asks for permission, follow your organisation’s installation policy.')
commands("""winget install --id Microsoft.VisualStudioCode -e --source winget
winget install --id Git.Git -e --source winget
winget install --id Python.Python.3.13 -e --source winget
winget install --id Posit.Quarto -e --source winget
winget install --id Mozilla.Firefox -e --source winget""")
prose('Visual Studio Code is the editor. Git retrieves the project. Python 3.13 runs supporting tools. Quarto builds the website and Firefox lets you check it. You can leave the editor extensions until you are ready to edit the site.')
finish('Before you continue','Close PowerShell and open it again from Start. This lets Windows find the new programs. Keep using this window unless a step names a different application.')

setup(6,'STAGES 1–2','Get your copy of the Info-Hub',
      'Git keeps track of the shared project files. You will use it to bring a copy onto this laptop. This folder is for public material and code only.')
step(1,'Check the programs you installed','Open Firefox from Start. In the new PowerShell window, enter each line separately.')
commands("""code --version
git --version
py -3.13 --version
py -3.13 -m pip --version
quarto --version
quarto check""")
prose('Look for version numbers, including Python 3.13. Quarto checks its installation. If a command is missing, reopen PowerShell and retry. If it still fails, return to page 5.')
step(2,'Create a home for the project',
     r'Press Windows key + E to open File Explorer. Select This PC, then the C: drive. Choose New > Folder and name it BNR. If the folder exists, open it. If IT requires another location, use that approved path throughout these instructions.')
step(3,'Copy the project from GitHub',
     r'If C:\BNR already contains an info-hub folder, stop and check with the BNR lead. Otherwise return to PowerShell. The second command downloads the project into a new folder. If asked, sign in to GitHub in your browser.')
commands(r"""Set-Location "C:\BNR"
git clone https://github.com/UWI-BNR/info-hub.git
Set-Location .\info-hub
git status
git remote -v""")
prose('Look for “On branch main” and “working tree clean”. The address beside origin should identify UWI-BNR/info-hub. Keep this window open.')
prose('Open info-hub in File Explorer. Look for docs, scripts and site. Choose View > Show > File name extensions so you can see endings such as .bat and .do.')
finish('Where to run the next commands',r'Your prompt should end in C:\BNR\info-hub>. If you open another PowerShell window, first run Set-Location "C:\BNR\info-hub" to get back here.')

setup(7,'STAGE 3','Prepare the private workspace',
      'The public project and private workspace sit in separate folders. The BNR helper creates empty folders. Your team supplies the authorised data and sets access permissions.')
step(1,'Confirm where private files may be stored',
     r'Use C:\BNR\info-hub-private only if IT has approved the location and restricted access to authorised users. Otherwise replace the example path below. Never put it inside info-hub or in a shared cloud folder.')
step(2,'Preview the folders before creating them',
     'Run all three lines in the same PowerShell window. The first two give short names to the folder and the helper. The third shows what would be created.')
commands(r"""$root = "C:\BNR\info-hub-private"
$helper = ".\scripts\powershell\setup-private-workspace.ps1"
& $helper -PrivateRoot $root -WhatIf""")
prose('Check the destination in the preview. If Windows blocks the script, stop and ask IT to review it. Keep the window open so the short names still work.')
step(3,'Create the folders and restore the three files',
     'Remove the preview option by running the line below. On a new machine, expect the helper to report missing inputs.')
commands('& $helper -PrivateRoot $root')
prose('Ask the BNR lead to restore these files securely. Each line starts inside the private folder. Check the historical file ends in v02.dta.')
commands("""data/frozen/releases/y2023/m12/bnr-cvd-indiv-full-202312-v02.dta
data/reference/population/wpp2024_brb_population_2010_2035_5y.dta
data/reference/population/who_world_standard_2000_2025.dta""",'PRIVATE FILES')
prose('For example, in the private folder open data, then frozen, releases, y2023 and m12 to find the historical file. The other two files both go in data, then reference, then population.')
finish('Check the result','Run the command in step 3 again. Look for PRESENT three times and “Missing retained inputs: 0”. This confirms that the files exist. The BNR lead should confirm they are the correct versions.')

setup(8,'STAGE 4','Tell Stata where your files are',
      'This step creates settings for this laptop. Each REDCap access key, called a token, belongs in a separate protected text file. Only its file location belongs in the settings.')
step(1,'Get the two file locations from your BNR lead',
     'Confirm that one file is for events and the other for mortality. Each contains just its own key on one line. Keep both files outside the public project. You do not need to open them or copy their contents.')
step(2,'Make your own copy of the settings template',
     r'In PowerShell, check you are in C:\BNR\info-hub. Run the first two lines. If the result is True, a local file already exists. Stop and ask the lead to check it before making changes.')
commands(r"""$cfg = ".\scripts\stata\config"
Test-Path "$cfg\bnr_paths_LOCAL.do" """.rstrip())
prose('Only if the answer is False, run these lines. The second opens your copy in Visual Studio Code, also called VS Code.')
commands(r"""Copy-Item "$cfg\bnr_paths_TEMPLATE.do" "$cfg\bnr_paths_LOCAL.do"
code "$cfg\bnr_paths_LOCAL.do" """.rstrip())
step(3,'Edit four lines and save the file',
     'Find “Machine-specific values”. Replace only the text between quotation marks on these four lines. Use your actual paths and forward slashes. The two token filenames below are examples. These lines belong in the editor.')
commands("""global BNR_REPO "C:/BNR/info-hub"
global BNR_PRIVATE "C:/BNR/info-hub-private"
global BNR_REDCAP_TOKEN_FILE "C:/BNR/info-hub-private/events.txt"
global BNR_MORT_REDCAP_TOKEN_FILE "C:/BNR/info-hub-private/deaths.txt" """.rstrip(),'EDIT IN VS CODE')
prose('Press Ctrl+S. Leave all other lines unchanged. In PowerShell, run git status. The local settings file should not appear as a change.')
finish('Save now. Test on the next page.','The settings file checks that the BNR copy of Python exists. Create it in Stage 5 before running the settings file in Stata.',3)

setup(9,'STAGES 5–6','Connect Python and Stata',
      'The BNR setup program creates a separate set of Python tools for this project. Then it prepares Stata to find those tools and display the BNR menu at startup.')
step(1,'Build the Python environment',
     r'In PowerShell, from C:\BNR\info-hub, run the command below. It downloads the packages listed by the project. Allow it to finish before opening Stata.')
commands(r'.\setup-bnr-python.bat -EnvironmentOnly')
prose('Check for a successful setup message. If a check fails, stop and record the first error. This command leaves your Stata startup file alone.')
step(2,'Check the settings and locate your personal folder',
     'Open Stata. Click its Command box near the bottom of the window. Enter one line at a time and press Enter. Change the first path if you chose a different project folder.')
commands("""do "C:/BNR/info-hub/scripts/stata/config/bnr_paths_LOCAL.do"
confirm file "$BNR_REDCAP_TOKEN_FILE"
confirm file "$BNR_MORT_REDCAP_TOKEN_FILE"
sysdir""",'STATA COMMAND')
prose('Look for “BNR paths loaded” and check the folders. A successful confirm file usually prints nothing. In the sysdir results, write down the folder beside PERSONAL. Close Stata completely before continuing.')
step(3,'Let the helper update Stata startup',
     'Return to PowerShell and run the following command. A window will ask you to select the Stata startup file.')
commands(r'.\setup-bnr-python.bat')
prose('Paste the PERSONAL folder path in the address bar of the file window and press Enter. Choose profile.do if it exists. Otherwise type profile.do in the file name box there. Confirm your selection. The helper backs up an existing profile before updating it.')
finish('Check the result','Look for “BNR PYTHON SETUP COMPLETED”. If the helper cannot update the profile, keep the original and the backup. Ask the BNR lead to review the message before retrying.')

setup(10,'STAGES 6–8','Check the complete installation',
      'These checks run locally. You can finish them without extracting any patient records, approving a release or publishing the website.')
step(1,'Restart Stata and look for User > BNR',
     'The menu should appear on its own. Run each line below in the Stata Command box. After python: the prompt changes. Enter the next three lines, including end, to return to Stata.')
commands("""display "$BNR_PYTHON_EXE"
python query
python:
from redcap import Project
print("BNR Python / PyCap check passed")
end""",'STATA COMMAND')
prose(r'Both Python paths should end in venv-info-hub\Scripts\python.exe inside your project. Check that the “PyCap check passed” message appears.')
step(2,'Open a private preview of the website',
     r'In File Explorer open C:\BNR\info-hub. Double-click start-bnr-info-hub-edit.bat. Check that VS Code opens and Firefox displays the local site. Open the Technical Manual. Close the separate Quarto preview command window when finished.')
step(3,'Build the full website on the laptop',
     'In PowerShell, run these lines in order. The first selects the project folder. The second activates BNR Python. If Windows blocks the script, ask IT for help.')
commands(r"""Set-Location "C:\BNR\info-hub"
.\venv-info-hub\Scripts\Activate.ps1
Set-Location site
quarto render
git status""")
prose('Check that the render finishes without errors. In File Explorer open site\\_site inside info-hub and double-click index.html. Inspect the manual. Stop if Git lists unexpected changes, private material or local settings. Do not commit any files as part of setup.')
finish('Record the outcome','Keep local-setup-notes.md outside Git. Record the date, versions, paths, file checks, menu, Python and website results. Never include token values. A live extract requires separate authorisation.')
c.save()
print(output)
