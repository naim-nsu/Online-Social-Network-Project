import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
S=pd.read_pickle('sample.pkl')
EV={'2026-06-05':'5 Jun','2026-07-21':'21 Jul','2026-08-18':'18 Aug','2026-09-03':'3 Sep','2026-09-13':'13 Sep','2026-11-19':'19 Nov'}
ACT=['industry','academia','civil society','government & politics','international org','media & other']
ST=['pro','anti','neutral']
ARG=['A0 No argument given','A1 Existential / catastrophic risk','A2 Loss of control & security','A3 Safety not ready yet','A4 Current harms & rights','A5 Power & accountability','A6 Economy & growth','A7 Innovation & benefits','A8 Race & rivals','A9 Overhyped risks','A10 Governance design']
PAIRS={'pair1':('NA',['Naim','Adnan']),'pair2':('AB',['Adnan','Abid']),'pair3':('NB',['Naim','Abid'])}
F='Arial'; hdr=Font(name=F,bold=True,color='FFFFFF'); hfill=PatternFill('solid',fgColor='141414'); body=Font(name=F,size=10)
inp=PatternFill('solid',fgColor='FFF2CC'); grey=PatternFill('solid',fgColor='EDEDED'); thin=Side(style='thin',color='BFBFBF')
ROWS=350
def build(pair, coder):
    blk, coders = PAIRS[pair]; other=[c for c in coders if c!=coder][0]
    A=S[S.block==blk].sort_values(['nearest_event','publish_date']).reset_index(drop=True)
    pre={'pair1':'A','pair2':'B','pair3':'C'}[pair]; nos=[f'{pre}{i+1:02d}' for i in range(len(A))]
    wb=Workbook(); g=wb.active; g.title='Guide'
    lines=[(f'Double coding {pair} ({" + ".join(coders)}) – codebook v2',True),(f'Coder: {coder}  ·  same articles as {other}',False),('',False),
    ('How to use',True),
    (f'1. Read each article on the "Articles" tab ({nos[0]}–{nos[-1]}, {len(A)} articles, all six event windows).',False),
    ('2. This time YOU find the statements (unlike the reliability set): one row per statement on the "Coding" tab. Section 2 of the codebook says what counts as a statement.',False),
    ('3. Per row: Article (dropdown), Statement no. (1, 2, 3 … within the article), Snippet (the quote or sentence, max ~40 words, copy-paste), Actor (full name as first given), Actor org, then Actor type, Stance, Argument, Notes.',False),
    ('4. Articles with no codable statement: add one row with the article number and "none" as the snippet, so we know you read it.',False),
    ('5. Work alone. Compare with your partner only after both sheets are finished; then resolve disagreements together (gold standard).',False),
    ('',False),('Stance – decide per actor per article (v2, section 5)',True),
    ('First note each actor\'s pause position anywhere in the article; all statements of that actor in that article get that stance.',False),
    ('pro = supports a pause, slowdown, moratorium, ban or pacing of frontier development (also a company pausing or slowing its own development)',False),
    ('anti = opposes it, incl. "regulate instead", "not unless rivals stop", "we must not lose our edge / the race"',False),
    ('neutral = no pause position anywhere in the article; warnings, praise, regulation, kill switches, metaphors alone do not count',False),
    ('',False),('Argument – decision order (v2, section 6)',True),
    ('1. Reason given? → the reason (A1–A9); generic "serious risks" is not a reason; several reasons → the one justifying the position, tie → the first.',False),
    ('2. No reason, but how to govern (treaty, law, audits, kill switch, dialogue) → A10.   3. Neither → A0 (only with pro or anti).',False),
    ('',False),('Not a statement',True),
    ('Unnamed groups ("critics", "experts"), pure facts, the reporter\'s own framing in news text, positions dated before June 2026, neutral + no argument.',False),
    ('',False),('Actor types',True)]+[(x,False) for x in ACT]+[('Op-ed authors by printed affiliation; think tanks = civil society; founders, former staff, company coalitions = industry.',False),('',False),('Arguments',True)]+[(x,False) for x in ARG]+[
    ('',False),('Full rules and pilot examples: docs/codebook_v2.md.',False)]
    for i,(t,b) in enumerate(lines,1):
        c=g.cell(i,1,t); c.font=Font(name=F,bold=b,size=13 if i==1 else 10); c.alignment=Alignment(wrap_text=True,vertical='top')
    g.column_dimensions['A'].width=140
    s=wb.create_sheet('Coding')
    cols=['Article','Statement no.','Snippet','Actor','Actor org','Actor type','Stance','Argument','Notes / doubts']
    for j,(h,w) in enumerate(zip(cols,[9,10,62,22,24,20,10,32,36]),1):
        c=s.cell(1,j,h); c.font=hdr; c.fill=hfill; c.alignment=Alignment(wrap_text=True,vertical='top'); s.column_dimensions[c.column_letter].width=w
    for i in range(2,ROWS+2):
        for j in range(1,10):
            c=s.cell(i,j); c.font=body; c.alignment=Alignment(wrap_text=True,vertical='top'); c.border=Border(bottom=thin); c.fill=inp
    s.freeze_panes='A2'
    a=wb.create_sheet('Articles')
    acols=['No','Event window','Before / after','Outlet','Date','Title','URL','Article ID','Full text']
    for j,(h,w) in enumerate(zip(acols,[6,10,10,18,11,40,30,18,110]),1):
        c=a.cell(1,j,h); c.font=hdr; c.fill=hfill; c.alignment=Alignment(wrap_text=True,vertical='top'); a.column_dimensions[c.column_letter].width=w
    for i,r in A.iterrows():
        vals=[nos[i],EV[r.nearest_event],r.side,r.media_name,str(r.publish_date)[:10],r.title,r.url,r.id,str(r.text)]
        for j,v in enumerate(vals,1):
            c=a.cell(i+2,j,v); c.font=body; c.alignment=Alignment(wrap_text=True,vertical='top')
        a.row_dimensions[i+2].height=400
    a.freeze_panes='A2'
    l=wb.create_sheet('Lists')
    for j,(name,vals) in enumerate([('articles',nos),('actor_type',ACT),('stance',ST),('argument',ARG)],1):
        l.cell(1,j,name).font=Font(name=F,bold=True)
        for i,v in enumerate(vals,2): l.cell(i,j,v).font=body
    l.sheet_state='hidden'
    for col,rng in [('A',f"=Lists!$A$2:$A${len(nos)+1}"),('F',"=Lists!$B$2:$B$7"),('G',"=Lists!$C$2:$C$4"),('H',"=Lists!$D$2:$D$12")]:
        dv=DataValidation(type='list',formula1=rng,allow_blank=True,showErrorMessage=True,errorTitle='Pick from the list',error='Please choose a value from the dropdown.')
        s.add_data_validation(dv); dv.add(f'{col}2:{col}{ROWS+1}')
    wb.active=1
    fn=f'coding_{pair}_{coder.lower()}.xlsx'; wb.save(fn); return fn, len(A)
for p,(b,cs) in PAIRS.items():
    for c in cs: print(build(p,c))
# sample list without text, for the repo
out=S.assign(pair=S.block.map({v[0]:k for k,v in PAIRS.items()}))
out=out.sort_values(['pair','nearest_event','publish_date'])
out['no']=out.groupby('pair').cumcount().add(1)
out['no']=out.pair.map({'pair1':'A','pair2':'B','pair3':'C'})+out['no'].map('{:02d}'.format)
out=out[['pair','no','id','nearest_event','side','publish_date','media_name','title','url']]
out.to_csv('08_coding_sample.csv',index=False)
