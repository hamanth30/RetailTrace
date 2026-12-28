"""Read-only source audit. Run from root. --write refreshes reports and private detail."""
import argparse
import sys
from hashlib import sha256
from itertools import combinations
from math import asin, cos, radians, sin, sqrt
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FILES = ['outlets', 'billing-monthly', 'visit-log', 'bdms']
O, B, V = 'Outlet Code', 'BDM Code', 'Visit ID'
KEYS = [[O], [O, 'Month'], [V], [B]]
ALIASES = {'Cbe': 'Coimbatore', 'Madras': 'Chennai', 'Mdu': 'Madurai', 'Nellai': 'Tirunelveli',
               'Tanjore': 'Thanjavur', 'Tiruchirappalli': 'Trichy', 'Tiruppur': 'Tirupur'}
DATES = {'Joined': ['%Y-%m-%d'], 'Onboarded': ['%d/%m/%Y','%Y-%m-%d','%d-%b-%y'],
         'Visit Date': ['%d/%m/%Y','%Y-%m-%d'], 'Month': ['%Y-%m'], 'Check In':['%H:%M']}
TYPES = {'Month':'DATE', 'Check In':'TIME', 'Units':'INTEGER', 'Value':'NUMERIC',
         'Latitude':'NUMERIC','Longitude':'NUMERIC','Duration (mins)':'INTEGER',
         'Credit Days':'TEXT'}
NOTES = {
    O:'Outlet identifier, OA + 4 digits observed', B:'Staff identifier, BDM + 3 digits',
    V:'Historical event, V + 5 digits', 'Name':'Staff display label, private',
    'Outlet Name':'Nonunique label, nullable even on master. Preserve historical snapshot',
    'BDM Name':'Historical staff label, private', 'Owner Name':'Private owner label',
    'Territory':'BDM coverage label, no boundary', 'Town':'Locality, keep raw spelling',
    'Type':'Channel, validate against observed set', 'Phone':'Private text, flag placeholders and formats',
    'Status':'Reported state, effective date unknown', 'Credit Days':'Raw terms, parse day counts separately, keep COD distinct',
    'Latitude':'Private degrees within ±90', 'Longitude':'Private degrees within ±180',
    'Month':'Billing period, store first day', 'Value':'Exact billed amount, currency unspecified, review negatives',
    'Units':'Reported count, review negatives', 'Onboarded':'Outlet onboarding day, review century',
    'Joined':'BDM joining day', 'Visit Date':'Reported visit day', 'Check In':'Local reported time, zone unspecified',
    'Duration (mins)':'Reported minutes, review nonpositive', 'Purpose':'Reported reason, normalize variants',
    'Remarks':'Free text, potentially sensitive, no structured outcomes'}
WEIGHTS = (35,30,20,15)
BANDS = (75,45)
REFERENCE = '2026-07-31'


def fingerprint():
    return {n:sha256((ROOT/'data/raw'/f'{n}.csv').read_bytes()).hexdigest() for n in FILES}


def distance(a,b,c,d):
    h = sin(radians(c-a)/2)**2 + cos(radians(a))*cos(radians(c))*sin(radians(d-b)/2)**2
    return 12742000*asin(sqrt(min(1,h)))


def parse(column, x):
    if column in DATES:
        result = pd.Series(pd.NaT, index=x.index, dtype='datetime64[ns]')
        for fmt in DATES[column]:
            result = result.fillna(pd.to_datetime(x, format=fmt, errors='coerce'))
        return result
    return pd.to_numeric(x, errors='coerce')


def comparison(prev, cur):
    if pd.isna(prev) or pd.isna(cur):
        return 'Both absent' if pd.isna(prev) and pd.isna(cur) else (
            'Prior absent' if pd.isna(prev) else 'Current absent')
    if min(prev,cur)<0:
        return 'Review adjustment'
    if prev==0:
        return 'Zero baseline'
    return 'Decline' if cur<prev else 'Growth' if cur>prev else 'Flat'


def score(prev,cur,days,history,cap,weights=WEIGHTS,bands=BANDS):
    known = pd.notna
    if any(known(x) and x<0 for x in (prev,cur,days,history)):
        return [None]*5+['Review']
    decline = max(0,1-cur/prev) if known(prev) and prev>0 and known(cur) and cur>0 else None
    age = min(days/30,1) if known(days) else None
    potential = min(history/cap,1) if known(history) and cap>0 else None
    dormant = int(cur==0) if known(cur) and known(history) and history>0 else None
    factors = [decline,age,potential,dormant]
    active = [(w,f) for w,f in zip(weights,factors) if f is not None]
    if pd.isna(prev) or age is None or potential is None or (decline is None and dormant is None):
        return factors+[None,'Review']
    points = round(100*sum(w*f for w,f in active)/sum(w for w,f in active),2)
    return factors+[points,'High' if points>=bands[0] else 'Medium' if points>=bands[1] else 'Low']


def profile(frames):
    lines = ['# Source dictionary', ('Raw distinct excludes blanks. Read as text first. Null reflects observed blanks. '
             'Require keys, reject missing required fields and preserve raw values for review. Bad counts are conversion failures.')]
    for n,df,key in zip(FILES,frames,KEYS):
        lines += [f'## {n}.csv ({len(df)} × {len(df.columns)})',
                  f'Candidate key {key}. Extra exact rows {df.duplicated().sum()}, extra key rows {df.duplicated(key).sum()}.',
                  '|Column|Inferred|Target|Blank n (%)|Nullable|Distinct|Outer spaces|Bad|Meaning / checks|',
                  '|---|---|---|---|---|---|---|---|---|']
        for c,x in df.items():
            t = x.str.strip().replace('',pd.NA).dropna()
            nulls = len(x)-len(t)
            dtype = TYPES.get(c,'DATE' if c in DATES else 'TEXT')
            y = parse(c,t) if not dtype.startswith('TEXT') else t
            fmt = ', '.join(DATES.get(c,[]))
            lines.append(f'|{c}|{y.dtype}|{dtype}|{nulls} ({100*nulls/len(x):.2f}%)|'
                         f'{"yes" if nulls else "no"}|{x[x.str.strip()!=""].nunique()}|{(x!=x.str.strip()).sum()}|'
                         f'{y.isna().sum()}|{NOTES[c]} {fmt}|')
    lines.append('Use day-first slashes and English month abbreviations. Preserve identifiers including zeros. '
                 'Retain phone text with restricted access. Review nonstandard labels before mapping. '
                 'Reject conflicting keys into a private exception report, never silently merge by name.')
    lines.extend(['', '## Phase 2 database mapping', 'Headers below follow source order. Only reporting_town is added for normalized territory matching.'])
    for name,df,table in zip(FILES,frames,['outlets','monthly_billing','historical_visits','bdms']):
        lines.extend(['',f'### {name}.csv -> {table}', '|Header|Column|','|---|---|'])
        for label in df:
            column = label.lower().replace(' ','_').replace('(','').replace(')','')
            lines.append(f'|{label}|{column}|')
    return '\n'.join(lines)+'\n'


def analyze(frames):
    o,b,v,m = [df.apply(lambda x:x.str.strip().replace('',pd.NA)).copy() for df in frames]
    out = ['# Data analysis', 'Rebuild with python scripts/analyze_data.py --write. See DATA_DICTIONARY.md for per-field audits.']
    def show(title,table):
        out.extend(['### '+title,'~~~',table.to_string(),'~~~'])
    for df,key in zip([o,b,v,m],KEYS):
        if df[key].isna().any().any() or df.duplicated(key).any():
            raise ValueError(f'Inspect invalid or ambiguous keys {key}')
        for c in df:
            if c in DATES or c in TYPES and c!='Credit Days':
                parsed = parse(c,df[c])
                if (df[c].notna() & parsed.isna()).any():
                    raise ValueError(f'Invalid {c}')
                if c!='Check In':
                    df[c] = parsed
    o = o.set_index(O)
    m = m.set_index(B)
    o['town'] = o.Town.str.title().replace(ALIASES)
    o['candidate'] = o.town.map(m.reset_index().set_index('Territory')[B])
    out.append('One outlet has one reported town and type per master row. Many outlets may share each. Each BDM has one distinct territory. No outlet territory key exists. Candidate links require review. See DATABASE_DESIGN.md for keys.')
    out.append('## Relationships and review flags')
    for x,y,label in [(b[O],o.index,'Billing → outlet'),(v[O],o.index,'Visit → outlet'),(v[B],m.index,'Visit → BDM')]:
        out.append(f'{label} many to one. Matched {x.isin(y).sum()}/{len(x)}, orphan rows {(~x.isin(y)).sum()}, '
                   f'distinct parents {x.nunique()}, unused parents {(~y.isin(x)).sum()}.')
    for df,c,pattern in [(o.reset_index(),O,'OA[0-9]{4}'),(m.reset_index(),B,'BDM[0-9]{3}'),(v,V,'V[0-9]{5}')]:
        out.append(f'{c} unexpected master/event pattern {sum(~df[c].str.fullmatch(pattern))}.')
    for df in [o,m]:
        out.append(f'{len(df)} master rows, nonblank phones outside 10 digits or 91 + 10 after removing punctuation '
                   f'{sum(~df.Phone.dropna().str.replace(r"\D","",regex=True).str.fullmatch("(91)?[0-9]{10}"))}.')
    out.append(f'Onboarding {o.Onboarded.min().date()} to {o.Onboarded.max().date()}, joining '
               f'{m.Joined.min().date()} to {m.Joined.max().date()}. Visits before onboarding '
               f'{sum(v["Visit Date"]<v[O].map(o.Onboarded))}, before joining {sum(v["Visit Date"]<v[B].map(m.Joined))}. '
               f'Billing before onboarding month {sum(b.Month.dt.to_period("M")<b[O].map(o.Onboarded).dt.to_period("M"))}.')
    for col,df in [('Town',o),('Status',o),('Credit Days',o),('Purpose',v)]:
        show(col+' raw counts',df[col].value_counts(dropna=False))
    out.append(f'Town aliases proposed after title casing {ALIASES}. Validate with business. '
               'Normalize case on status and merge followup/Follow up and routine/Routine visit only in reporting. '
               'Neither names nor phone numbers are identifiers.')
    v['town'] = v[O].map(o.town)
    v['Type'] = v[O].map(o.Type)
    b['town'] = b[O].map(o.town)
    b['Type'] = b[O].map(o.Type)
    for c in ['town','Type']:
        show(c+' distribution',pd.DataFrame({'outlets':o[c].value_counts(),'visits':v[c].value_counts(),
             'billing rows':b[c].value_counts(),'billed outlets':b[b.Value>0].groupby(c)[O].nunique()}))
        show(c+' recorded value',b.pivot_table(index=c,columns='Month',values='Value',aggfunc='sum'))
    show('Visit counts by BDM and inferred town',pd.crosstab(v.town,v[B]))
    show('BDM territory and activity',m[['Territory']].assign(visits=v[B].value_counts(),
         outlets=v.groupby(B)[O].nunique(),town_candidates=o.candidate.value_counts()))
    grouped = v.groupby(O)
    o['visits'] = grouped.size().reindex(o.index,fill_value=0)
    o['last'] = grouped['Visit Date'].max()
    o['days'] = (pd.Timestamp(REFERENCE)-o['last']).dt.days
    o['visitors'] = grouped[B].nunique().reindex(o.index,fill_value=0)
    align = v[B]==v[O].map(o.candidate)
    o['assignment'] = 'Unassigned'
    o.loc[o.candidate.notna(),'assignment'] = 'Inferred'
    o.loc[o.index.isin(v.loc[~align,O]),'assignment'] = 'Ambiguous'
    show('Assignments by candidate territory',pd.crosstab(o.candidate,o.assignment))
    show('Assignments by distinct historical visitors',pd.crosstab(o.assignment,o.visitors))
    out.append(f'No explicit ownership. {align.sum()} visits agree with town candidate, {sum(~align)} disagree. '
               f'Name differences where both labels present after trim, outlet '
               f'{(v["Outlet Name"]!=v[O].map(o["Outlet Name"])).fillna(False).sum()}, BDM '
               f'{sum(v["BDM Name"]!=v[B].map(m.Name))}.')
    same = v.groupby([O,'Visit Date']).size()
    out.append(f'Visits {v["Visit Date"].min().date()} to {v["Visit Date"].max().date()}. '
               f'{sum(same>1)} outlet-days have multiple IDs ({same[same>1].sum()} events), '
               f'{v.duplicated([O,"Visit Date",B,"Check In"]).sum()} extra same staff/time keys. '
               'Retain separate IDs as possible repeat visits pending review. '
               f'{sum(o.visits>1)} outlets revisited, {sum(o.days>30)} last seen over 30 days ago. '
               f'Average per visited outlet {o.visits[o.visits>0].mean():.2f}.')
    show('Visits and days since last event at '+REFERENCE,o[['visits','days']].describe())
    show('Minutes including missing',v['Duration (mins)'].value_counts(dropna=False))
    out.append('Review durations under 10 or over 120 minutes and nonpositive entries. '
               'No visit GPS fields. All event distances unavailable, inside/outside counts and distribution unknown. '
               'Short or incomplete records are review signals only.')

    valid = o.Latitude.between(-90,90)&o.Longitude.between(-180,180)
    missing = o[['Latitude','Longitude']].isna().any(axis=1)
    out.append(f'## Counter proximity\n{valid.sum()} valid, {missing.sum()} incomplete, '
               f'{sum(~valid & ~missing)} invalid. Haversine metres, unique unordered pairs.')
    for area,subset in [('All',o[valid]),('Madurai',o[valid & o.town.eq('Madurai')])]:
        pairs = sorted((distance(a,b,c,d),x,y) for (x,a,b),(y,c,d) in
                       combinations(subset[['Latitude','Longitude']].itertuples(name=None),2))
        out.append(f'{area} ({len(subset)} sites) cumulative pairs '
                   +str({r:sum(z<=r for z,_,_ in pairs) for r in (0,25,50,75,100)})
                   +f'. Closest {pairs[:3]}.')
    out.append('Nearby pins can share an accuracy circle. Coordinates describe registration, not which counter was visited. '
               'Exact matches may also reflect reused coordinates.')
    out.append('## Monthly billing')
    stats = b.groupby('Month').agg(rows=(O,'size'),distinct=(O,'nunique'),positive=('Value',lambda x:sum(x>0)),
                                 zero=('Value',lambda x:sum(x==0)),total=('Value','sum'),peak=('Value','max'))
    show('Average uses only positive rows',stats.assign(avg=(stats.total/stats.positive).round(2)))
    out.append(f'Negative values {sum(b.Value<0)}, negative units {sum(b.Units<0)}, '
               f'inconsistent zeros {sum((b.Units==0)!=(b.Value==0))}. '
               f'Above empirical 99th percentile {b.Value.quantile(.99):.2f} count {sum(b.Value>b.Value.quantile(.99))}. '
               'No transaction ID, returns flag, currency, profit or collections ledger. Unique outlet-month suggests aggregates. '
               'Similar June and July row counts do not establish closure.')
    months = pd.date_range(b.Month.min(),b.Month.max(),freq='MS')
    hist = b.pivot(index=O,columns='Month',values='Value').reindex(index=o.index,columns=months)
    hist.columns = months.strftime('%Y-%m')
    positive = hist.gt(0).fillna(False)
    ever = positive.any(axis=1)
    prev,cur = hist.iloc[:,-2], hist.iloc[:,-1]
    potential = hist.iloc[:,:-1].mean(axis=1)
    cap = potential[potential>0].quantile(.9)
    o['comparison'] = [comparison(x,y) for x,y in zip(prev,cur)]
    out.append(f'{hist.isna().sum().sum()} missing cells. All months positive {positive.all(axis=1).sum()}, '
               f'intermittent (some but fewer than all positive) {sum(ever & ~positive.all(axis=1))}, '
               f'no rows {hist.isna().all(axis=1).sum()}, only zero rows {sum(~ever & hist.notna().any(axis=1))}, '
               f'previous positive then latest absent {sum(ever & cur.isna())}. '
               f'Prior observed mean P90 among positive means {cap:.4f}.')
    show('Latest calendar comparison',o.comparison.value_counts())
    out.append(f'At or above P90 and declining {sum((potential>=cap)&o.comparison.eq("Decline"))}.')
    results = pd.DataFrame([score(*row,cap) for row in zip(prev,cur,o.days,potential)],
                           columns=['drop','age','scale','zero','points','band'],index=o.index)
    detail = o[['town','Type','candidate','assignment','visits','last','days','visitors','comparison']].join(hist).join(results)
    detail['prior_mean'] = potential
    detail = detail.sort_values(['points','days',O],ascending=[False,False,True])
    show('Recorded gap and priority',pd.crosstab(detail.comparison,detail.band))
    show('Prototype counts',pd.crosstab(detail.band,detail.assignment))
    samples = []
    for col in ['band','comparison']:
        for _,g in detail.groupby(col):
            samples.append(g.iloc[0].name)
    samples.extend(detail.index[detail.zero.eq(1)][:1])
    samples.extend(detail.index[(detail.band=='High') & (detail.assignment=='Inferred')][:2])
    samples.extend(detail.index[(detail.band=='Medium') & (detail.assignment=='Inferred') & (detail.comparison=='Decline')][:2])
    show('Reproducible examples',detail.loc[list(dict.fromkeys(samples))].round(dict.fromkeys(['drop','age','scale','zero','prior_mean'],4)))
    show('Latest events for examples',v[v[O].isin(samples)].sort_values(['Visit Date',V]).groupby(O).tail(1)
         [[O,B,V,'Visit Date','Check In','Duration (mins)','Purpose']])
    out.append('Private per-outlet value series, assignment candidates, counts, last dates and scores go to data/derived/outlets.csv. '
               'See BUSINESS_RULES.md for assumptions. No source changes or imputations.')
    return '\n\n'.join(out)+'\n',detail


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--write',action='store_true')
    args = cli.parse_args()
    before = fingerprint()
    try:
        frames = [pd.read_csv(ROOT/'data/raw'/f'{n}.csv',dtype='string',keep_default_na=False) for n in FILES]
        dictionary = profile(frames)
        report,detail = analyze(frames)
        report += '\n## Input SHA-256\n\n'+'\n'.join(f'- {n}.csv {h}' for n,h in before.items())+'\n'
        if args.write:
            (ROOT/'data/derived').mkdir(exist_ok=True)
            detail.to_csv(ROOT/'data/derived/outlets.csv')
            for name,body in [('DATA_ANALYSIS',report),('DATA_DICTIONARY',dictionary)]:
                (ROOT/'docs'/f'{name}.md').write_text(body,encoding='utf-8')
        else:
            sys.stdout.reconfigure(encoding='utf-8')
            print(dictionary,report)
        print(dict(zip(FILES,map(len,frames))),detail.band.value_counts().to_dict())
    finally:
        if before!=fingerprint():
            raise RuntimeError('Source hashes changed during analysis')
        print('SHA-256 unchanged for all four sources')


if __name__=='__main__':
    main()


