"""Build the introduction, monthly workflow sheet and the Windows installation guide in the current folder with ReportLab 4.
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
output = Path.cwd() / 'BNR_Monthly_Workflow_v0.1.pdf'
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
c.setTitle('BNR | Monthly release workflow')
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
def begin(n,section,heading,accent=blue):
    global page
    page=n
    c.bookmarkPage(str(n))
    c.addOutlineEntry(heading,str(n))

    rect(39,29,517,2,accent)
    title(39,50,'BARBADOS NATIONAL REGISTRY    /    INFO-HUB',8.8,navy)
    title(556,50,section,8.8,accent,align='right')
    title(39,89,heading,21.2,width=518)
def end():
    line(39,796,556,796)
    txt(39,814,'BNR staff guide    /    Draft 0.1    /    23 December 2026',8.6,muted)
    txt(459,814,'Source 3574cf6',8.5,muted,align='right')
    title(556,814,f'{page:02}   /   {pages:02}',9,navy,align='right')
    c.showPage()
def note(y,heading,body,k=1):
    lines=simpleSplit(body,R,10.9,484)
    height=47+len(lines)*14.6
    rect(39,y,517,height,pale[k])
    rect(39,y,4,height,cols[k])
    title(54,y+21,heading,12,cols[k])
    para(54,y+40,484,body,10.9,14.6)
    return y+height

def monthly_workflow(n):
    begin(n,'STAFF ORIENTATION','From a monthly extract to the website')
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


pages=1
monthly_workflow(1)
c.save()
print(output)
pages=8
output=Path.cwd()/'Installing_the_BNR_Info-Hub_v0.1.pdf'
c=Canvas(str(output),pagesize=A4,invariant=1)
c.setTitle('Installing the BNR Info-Hub')
c.setAuthor('BNR Refit | Team guide')
begin(1,'STAFF GUIDE    /    WINDOWS','Installing the BNR Info-Hub')
para(39,120,512,'Start with a Windows laptop and a working copy of Stata. Use the same software for both routes. Before installation, agree which tasks you will perform and which data you may use.',11.6,16,limit=3)
for i,(head,body) in enumerate([
    ('Learning installation','Read the code, explore the local website and practise with a colleague. Staff who maintain REDCap may use real records for an agreed exercise in an approved private workspace. Stop before approval or publication.'),
    ('Operational installation','Run the tasks assigned to you for scheduled releases. Your BNR lead confirms the data sources and workspace. Approval, publication and changes to shared code each require their own authority.')]):
    y=178+117*i
    rect(39,y,517,105,pale[i])
    circle(63,y+23,14,cols[i])
    title(63,y+27,'AB'[i],11,white,align='mid')
    title(88,y+26,head,13.6,cols[i])
    para(88,y+46,448,body,10.7,14.6,limit=4)
title(39,434,'Agree access separately',15.6)
for i,(heading,body) in enumerate([
    ('Shared code','The GitHub administrator checks effective access, including team membership. Use Read for both staff routes. Only designated code maintainers need write access.'),
    ('REDCap and files','Agree which records may be exported and where they may be stored. Confirm any API token separately. A training exercise must use a separate private folder, away from live outputs.'),
    ('Release decisions','The menu can show actions outside your role. The BNR lead confirms who may approve and publish. Neither route automatically grants those permissions.')]):
    y=461+63*i
    line(39,y-13,555,y-13)
    title(39,y+2,heading,11.1,teal)
    para(175,y+2,378,body,10.4,13.7,limit=4)
note(647,'What Read access protects','It prevents changes to the shared repository. You can still change files on your laptop. Keep practice edits separate and never use modified code with real records.',3)
jump(39,768,'02   Install software',2)
jump(199,768,'04   Private workspace',4)
jump(389,768,'08   Check your route',8)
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

setup(2,'STAGE 1','Start with a Windows laptop',
      'This walkthrough assumes you already use Stata. You can paste the commands exactly as shown when using the example folders. You do not need to write Python code.')
step(1,'Check your computer and access',
     'Use your usual Windows account on a 64-bit Windows 11 laptop. Open Stata and type about in its Command box. Press Enter. The current BNR settings file specifies Stata 19. If yours is older, check with the BNR lead before continuing.')
prose('Agree the private folder and three retained files with your lead. For fresh extracts, arrange your own authorised token for each relevant project. Ask IT to confirm you can install software.')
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

setup(3,'STAGES 1–2','Get your copy of the Info-Hub',
      'Git keeps track of the shared project files. You will use it to bring a copy onto this laptop. This folder is for public material and code only.')
step(1,'Check the programs you installed','Open Firefox from Start. In the new PowerShell window, enter each line separately.')
commands("""code --version
git --version
py -3.13 --version
py -3.13 -m pip --version
quarto --version
quarto check""")
prose('Look for version numbers, including Python 3.13. Quarto checks its installation. If a command is missing, reopen PowerShell and retry. If it still fails, return to page 2.')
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

setup(4,'STAGE 3','Prepare the private workspace',
      'The public project and private workspace sit in separate folders. The BNR helper creates empty folders. Your team supplies the authorised data and sets access permissions.')
step(1,'Confirm where private files may be stored',
     r'Use the private folder approved for your route. For learning, replace the example path here and on page 5 with the separate practice folder. Keep it outside info-hub and shared cloud folders. Ask IT to restrict access.')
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

setup(5,'STAGE 4','Tell Stata where your files are',
      'This step creates settings for this laptop. Each REDCap access key, called a token, belongs in a separate protected text file. Only its file location belongs in the settings.')
step(1,'Confirm the token file locations with your lead',
     'Use separate files for events and mortality, one key per file. Without export permission, use an agreed path outside Git for the unavailable file and skip its check on page 6. Never borrow a colleague’s token.')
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

setup(6,'STAGES 5–6','Connect Python and Stata',
      'The BNR setup program creates a separate set of Python tools for this project. Then it prepares Stata to find those tools and display the BNR menu at startup.')
step(1,'Build the Python environment',
     r'In PowerShell, from C:\BNR\info-hub, run the command below. It downloads the packages listed by the project. Allow it to finish before opening Stata.')
commands(r'.\setup-bnr-python.bat -EnvironmentOnly')
prose('Check for a successful setup message. If a check fails, stop and record the first error. This command leaves your Stata startup file alone.')
step(2,'Check the settings and locate your personal folder',
     'Open Stata. Click its Command box near the bottom of the window. Adjust the first path as needed. Press Enter after each line. Skip each confirm file line for which you have no token.')
commands("""do "C:/BNR/info-hub/scripts/stata/config/bnr_paths_LOCAL.do"
confirm file "$BNR_REDCAP_TOKEN_FILE"
confirm file "$BNR_MORT_REDCAP_TOKEN_FILE"
sysdir""",'STATA COMMAND')
prose('Look for “BNR paths loaded” and check the folders. Only check authorised files. Success usually prints nothing. In the sysdir results, write down the folder beside PERSONAL. Close Stata completely before continuing.')
step(3,'Let the helper update Stata startup',
     'Return to PowerShell and run the following command. A window will ask you to select the Stata startup file.')
commands(r'.\setup-bnr-python.bat')
prose('Paste the PERSONAL folder path in the address bar of the file window and press Enter. Choose profile.do if it exists. Otherwise type profile.do in the file name box there. Confirm your selection. The helper backs up an existing profile before updating it.')
finish('Check the result','Look for “BNR PYTHON SETUP COMPLETED”. If the helper cannot update the profile, keep the original and the backup. Ask the BNR lead to review the message before retrying.')

setup(7,'STAGES 6–8','Check the complete installation',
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
prose('Check the render for errors. In File Explorer open site\\_site inside info-hub and double-click index.html. Inspect the manual. Stop if Git lists unexpected changes, private material or local settings. Do not commit any files as part of setup.')
finish('Record the outcome','Keep local-setup-notes.md outside Git. Record the date, versions, paths, file checks, menu, Python and website results. Never include token values. A live extract requires separate authorisation.')
begin(8,'STAFF GUIDE    /    HANDOVER','Check your route before first use')
para(39,119,516,'Use this page with your BNR lead. The installation checks establish that the tools work. They do not test live REDCap access or grant permission to release a result.',11.5,16.1,limit=3)
title(39,182,'For both installations',15.7)
for i,body in enumerate([
    'The GitHub administrator has checked the account’s effective role. A team member using the code has Read access. No one needs to push a test change.',
    'The project is on the agreed main revision. The local settings file is untracked. Tokens and private data are outside the repository.',
    'Stata starts with the BNR menu and the Python check passes. The local website opens and the full build completes.',
    'The lead has confirmed the authorised data, the private folder and any permitted export. Technical access and release authority are recorded separately.']):
    y=211+i*54
    c.setLineWidth(1)
    c.setStrokeColor(HexColor(teal))
    c.rect(41,H-y-2,12,12,stroke=1,fill=0)
    para(67,y,482,body,10.8,14.7,limit=3)
for i,(head,body) in enumerate([
    ('A    Learning installation','Open the project folder and read a Stata file in scripts/stata. Find the corresponding task in the local Technical Manual. For a supervised exercise, agree the stopping point before you start. Use only the designated practice folder and verified code.'),
    ('B    Operational installation','Confirm the reporting period and your assigned step with the BNR lead. Follow the current operating procedure for the first supervised run. Check that the correct private workspace is active and that no existing release will be overwritten.')]):
    note(424+i*123,head,body,i)
title(39,697,'If something looks wrong',13.5,rust)
para(39,720,514,'Stop and record the page, step and first error. Remove patient details, access keys and private paths before sharing a message. For recovery, use the current Technical Manual or contact the BNR lead.',10.8,14.6,limit=3)
link(39,779,'Workstation setup and recovery',web+'technical/getting-started/workstation-setup.html')
end()
c.save()
print(output)

# Introductory guide. Reuse the single-page handout for the monthly workflow.
pages=5
output=Path.cwd()/'BNR_Introduction_v0.1.pdf'
c=Canvas(str(output),pagesize=A4,invariant=1)
c.setTitle('Introducing the BNR Info-Hub | A guide for staff')
c.setAuthor('Barbados National Registry')
methods=web+'methods/interpretation/'
begin(1,'GETTING STARTED','Introducing the BNR Info-Hub')
para(39,119,515,'The Barbados National Registry (BNR) brings together evidence on heart attacks, strokes and deaths from cardiovascular disease (CVD). This guide follows the figures from the public website back to the records and decisions behind them.',11.5,16,limit=4)
rect(39,188,517,78,navy)
title(55,211,'A first task for a new team member',13,white)
para(55,232,480,'A colleague needs the number of strokes recorded last year. Start with the events dashboard. Check the year is complete and read the measure before quoting it.',11,15,white,2)
for i,(name,body,a,url,b,url2) in enumerate([
    ('Explore events and deaths','Choose events to count episodes of illness or deaths to study mortality. Select the period, age group and sex. Use the tables to check the exact value behind a chart.',
     'Events dashboard',cvd+'metrics/burden/','Deaths dashboard',cvd+'metrics/mortality/'),
    ('Put the latest month in context','The rolling update brings together the latest month available for both series, the last three months and a longer trend. The annual report adds national estimates. Special studies examine topics such as survival after an event.',
     'Reports and updates',cvd,'Published tables',cvd+'tables/'),
    ('Check the definition','The public methods explain which records qualify and how BNR calculates each measure. Check the source and period covered before comparing two figures. A delay in reporting can change the apparent trend.',
     'Event definitions',methods+'classifying-cvd-events.html','Death definitions',methods+'classifying-cvd-deaths.html'),
    ('Reuse the evidence','Download summary tables in CSV or Stata format. The accompanying metadata explain the fields, labels and units. For a slide, save an events chart as PNG or SVG and retain the source, period and filters.',
     'Data downloads',web+'downloads/','Latest releases',web+'news/')]):
    y=302+i*108
    circle(57,y-4,15,cols[i])
    title(57,y,str(i+1),11.4,white,align='mid')
    title(86,y,name,13.3,cols[i])
    para(86,y+19,468,body,10.7,14.1,limit=4)
    link(86,y+79,a,url,cols[i])
    link(285,y+79,b,url2,cols[i])
    line(86,y+91,556,y+91)
for x,label,n in [(39,'02   Counting',2),(159,'03   Safeguards',3),(299,'04   Monthly workflow',4),(466,'05   Using data',5)]:
    jump(x,763,label,n)
end()

begin(2,'DEFINITIONS','What the Registry counts',teal)
para(39,120,517,'An event is a heart attack or stroke that meets the Registry’s clinical rules. One person can have several events. A transfer between hospitals for the same stroke still counts as one event.',11.5,16,limit=3)
rect(39,182,517,111,mint)
title(54,204,'TEACHING EXAMPLE    /    HOSPITAL RECORDS FOR ONE YEAR',9.5,teal)
for x,value,label in [(119,'120','strokes'),(291,'80','heart attacks'),(469,'200','CVD events')]:
    title(x,247,value,25,navy,align='mid')
    txt(x,273,label,11,teal,B,align='mid')
for x,symbol in [(205,'+'),(378,'=')]: title(x,248,symbol,20,teal,align='mid')
para(39,320,517,'The 200 events could involve fewer than 200 people. Two events in the same person must be at least 28 days apart and each must meet the clinical definition. BNR excludes duplicate records and people who live outside Barbados.',11,15.5,limit=4)
title(39,395,'Three ways to describe the same year',15.5)
for i,(name,detail) in enumerate([
    ('Hospital-recorded events','Start with eligible events found through hospital records. This is the basis for monthly reporting. Some people die before reaching hospital.'),
    ('Primary national estimate','For annual figures covering all ages, BNR estimates how many events hospital records missed. It checks for overlap and adds an estimate based on death certificates with Clear or Likely evidence of CVD.'),
    ('Inclusive national estimate','This repeats the calculation with Possible evidence included too. Compare it with the Primary estimate to see how much the result depends on less certain evidence. Never add the two estimates together.')]):
    y=415+i*86
    rect(39,y,517,81,pale[i])
    title(54,y+19,name,11.9,cols[i])
    para(54,y+37,485,detail,10.6,13.5,limit=4)
title(39,702,'Deaths are a separate measure',13)
para(39,723,516,'The mortality dashboard counts deaths using evidence on death certificates. A fatal stroke can appear in both series. Adding events and deaths would count some of the same episodes twice.',10.9,14.5,limit=3)
link(39,781,'Source and worked example in the BNR methods',web+'methods/measures/cvd-event-counts.html',teal)
end()

begin(3,'PRIVATE TO PUBLIC','How records become public figures',purple)
para(39,119,517,'An analyst works with individual records in a private workspace. A reader sees only the summaries cleared for publication. The website has no direct connection to the patient database.',11.5,16,limit=3)
for i,(name,body) in enumerate([
    ('Private records and calculations','An authorised analyst uses Stata to extract records from REDCap, the Registry database, for the chosen period. The team keeps a dated copy. Stata checks dates, applies the case definitions and calculates counts and rates.'),
    ('Proposed files for review','The workflow prepares summary tables and metadata together. It hides small counts and checks related figures. The proposed files remain private while a reviewer checks the results and the protection applied.'),
    ('Approval and release','An authorised reviewer records approval for a specific set of files. At publication, Stata checks them against the approved list. A missing or changed file stops the release. The team must resolve the difference before proceeding.'),
    ('The public website','Stata saves the official public release and copies it to the website folders. Quarto builds the web pages from these copies. The publisher checks the local preview and verifies the live site after the reviewed update goes online.')]):
    y=181+104*i
    if i<3: arrow(59,y+18,59,y+82,cols[i])
    circle(59,y+2,15,cols[i])
    title(59,y+6,str(i+1),11,white,align='mid')
    title(88,y+6,name,13,cols[i])
    para(88,y+27,464,body,10.9,14.6,limit=5)
rect(39,589,517,166,lilac)
title(54,613,'Why a second figure may disappear',13.5,purple)
para(54,636,484,'Imagine a table with just two groups. If the total is 20 and one group has 17 events, a reader can work out the hidden count of 3 by subtraction.',11,15,limit=3)
para(54,682,484,'BNR protects counts from 1 to 5. It may also hide a larger count, a total or a rate that gives away the small number. Checks extend across tables and releases. An asterisk (*) means the value is withheld. Never replace it with zero.',11,15,limit=4)
link(39,780,'How BNR protects confidentiality',methods+'confidentiality.html',purple)
jump(338,780,'Continue to the monthly workflow',4)
end()

monthly_workflow(4)
begin(5,'INTERPRETATION','Using a figure in a briefing',rust)
para(39,119,517,'Return to the request for last year’s stroke count. A service planner may need the volume of events. A colleague comparing years may need a rate. Choose the measure that matches the decision.',11.5,16,limit=3)
for i,(name,body) in enumerate([
    ('Count','Describe workload. In the teaching example, hospitals recorded 120 eligible strokes. A larger population can produce more events even if individual risk stays the same.'),
    ('Percentage','Describe the mix of events. Strokes accounted for 120 of the 200 CVD events, or 60%. This describes the share of recorded events that were strokes. It says nothing about the percentage of residents who had a stroke.'),
    ('Crude rate','Relate events to the size of the population. For an annual rate per 100,000, divide the year’s events by the population for that year and multiply by 100,000. Match the age and sex groups in both figures.'),
    ('Age-standardised rate','Compare years using the same reference age distribution. This reduces the effect of population ageing on the comparison. Use the observed count to plan for actual numbers of events.')]):
    y=179+i*88
    rect(39,y,517,83,pale[i])
    title(54,y+20,name,12,cols[i])
    para(54,y+39,485,body,10.6,13.5,limit=4)
title(39,562,'When two figures differ',15)
para(39,585,517,'Check the period, filters and definitions. Monthly hospital counts and annual national estimates cover different sources. Check the release dates too. Later extracts may include records that arrived after the first cut-off.',11,15,limit=4)
para(39,637,517,'If the figures still disagree, keep both references and ask the BNR team to check them before quoting either. Record the page or table, measure, filters and release date.',11,15,limit=3)
note(682,'Try it on the site','Find the stroke count for a complete year. Match it to the same hospital-recorded series in a table. Write one sentence naming the population, year, measure and source.',1)
link(39,783,'Compare counts, percentages and rates',methods+'counts-percentages-rates.html')
jump(416,783,'Back to the site guide',1)
end()
c.save()
print(output)
