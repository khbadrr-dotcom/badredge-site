"""Build state.json for the New York desk overlay.
Usage: python3 compute_state.py <nas-5m.json> <at ISO UTC> [out]
Bars json = TradingView MCP get-ohlcv output (OANDA:NAS100USD, 5m) with bars.t/o/h/l/c.
Days are TradingView trading days (roll at 17:00 New York)."""
import json,sys,datetime as dt
from zoneinfo import ZoneInfo
NY=ZoneInfo('America/New_York');UTC=dt.timezone.utc
TYP_OR=133; OR_YEAR=(51,249)   # MNQ first-15-min box: typical size, both sides taken % of days
def load(f):
    d=json.load(open(f))['bars'];return [(d['t'][i],d['o'][i],d['h'][i],d['l'][i],d['c'][i]) for i in range(len(d['t']))]
def tvday(ts): return (dt.datetime.fromtimestamp(ts,NY)+dt.timedelta(hours=7)).date()
def ny(D,h,m): return dt.datetime(D.year,D.month,D.day,h,m,tzinfo=NY).timestamp()
def fmt(x): return f"{x:,.0f}"
B=load(sys.argv[1]);AT=dt.datetime.fromisoformat(sys.argv[2].replace('Z','+00:00')).timestamp()
out=sys.argv[3] if len(sys.argv)>3 else 'state.json'
B=[b for b in B if b[0]+300<=AT]          # closed bars only
days={}
for b in B: days.setdefault(tvday(b[0]),[]).append(b)
keys=sorted(days);today=keys[-1];yd=days[keys[-2]]
yh=max(b[2] for b in yd);yl=min(b[3] for b in yd);yc=yd[-1][4]
T=days[today];op=ny(today,9,30);opened=AT>=op
ref_bars=[b for b in T if b[0]<op] if opened else T
px=ref_bars[-1][4]
st='above_high' if px>yh else 'below_low' if px<yl else ('inside_above_close' if px>yc else 'inside_below_close')
head={'above_high':"Above yesterday\u2019s high",'below_low':"Below yesterday\u2019s low",
 'inside_above_close':"Inside yesterday\u2019s range, above its close",'inside_below_close':"Inside yesterday\u2019s range, below its close"}[st]
tab=json.load(open('bias_table.json'))['nasdaq'][st]
dist=100*(px-yc)/yc
bias={'market':'Nasdaq','headline':head,'up':tab['up'],'lean':abs(tab['up']-50)>tab['ci'],'above':tab['above'],
 'label':(f"Open to close \u00b7 {tab['n']} days" if opened else f"If it opens here \u00b7 {tab['n']} days"),
 'ref':f"Vs yesterday\u2019s close ({abs(dist):.1f}% {'above' if dist>=0 else 'below'}{' at open' if opened else ' now'})"}
# opening range box 09:30-09:45 NY
def box(D,bars):
    a,b=ny(D,9,30),ny(D,9,45);bx=[x for x in bars if a<=x[0]<b]
    if len(bx)<3: return None
    hi=max(x[2] for x in bx);lo=min(x[3] for x in bx);after=[x for x in bars if b<=x[0]<ny(D,16,0)]
    top=next((x[0] for x in after if x[2]>hi),None);bot=next((x[0] for x in after if x[3]<lo),None)
    return hi,lo,top,bot,AT>=ny(D,16,0)
def hmny(ts): return dt.datetime.fromtimestamp(ts,NY).strftime('%H:%M')
bx=box(today,T) if AT>=ny(today,9,45) else None
if bx:
    hi,lo,top,bot,_=bx;size=hi-lo
    side=('both sides' if top and bot else 'top side' if top else 'bottom side' if bot else None)
    first=min([t for t in (top,bot) if t] or [0])
    p=(f"{'Wider' if size>TYP_OR*1.1 else 'Narrower' if size<TYP_OR*0.9 else 'About'} than usual. "+
       (f"{side.capitalize()} broke at {hmny(first)}." if side else "Still inside the box."))
    fact={'h':'Opening range, first 15 min','n':fmt(size),'sm':f'pts \u00b7 typical {TYP_OR}','p':p}
    today_txt=('both sides' if top and bot else 'top only' if top else 'bottom only' if bot else 'inside')
else:
    asia=[b for b in T if b[0]<ny(today,3,0)]
    ar=max(b[2] for b in asia)-min(b[3] for b in asia)
    fact={'h':'Nasdaq overnight range','n':fmt(ar),'sm':'pts so far','p':'The opening range box draws at the cash open.'}
    today_txt='box at the open'
# this week's finished days
mon=today-dt.timedelta(days=today.weekday());fin=[];
for D in keys:
    if mon<=D<today or (D==today and AT>=ny(D,16,0)):
        r=box(D,days[D])
        if r: fin.append(bool(r[2] and r[3]))
sc={'nm':'Session Opening Range','ev':'Counts days price breaks both the top and bottom of the first 15-min box.',
 'rows':[['This week, finished days',f'{sum(fin)} of {len(fin)}'],['Today so far' if not (bx and bx[4]) else 'Today',today_txt],['Past year',f'{OR_YEAR[0]}% of {OR_YEAR[1]} days']]}
ev=[('Cash open',ny(today,9,30)),('London close',dt.datetime(today.year,today.month,today.day,16,30,tzinfo=ZoneInfo('Europe/London')).timestamp()),('Desk ends',ny(today,13,0))]
S={'asof':dt.datetime.fromtimestamp(AT,UTC).isoformat().replace('+00:00','Z'),'max_age_h':6,'desk':'New York desk',
 'foot':'New York time. Odds from TradingView days, Dec 2025 to Dec 2026.','bias':bias,'fact':fact,'sc':sc,
 'events':[{'label':l,'utc':dt.datetime.fromtimestamp(t,UTC).isoformat().replace('+00:00','Z')} for l,t in sorted(ev,key=lambda x:x[1])],
 'check':{'yday_high':yh,'yday_low':yl,'yday_close':yc,'ref_price':px,'state':st}}
json.dump(S,open(out,'w'),indent=1,ensure_ascii=False)
print(json.dumps(S['check']),'|',bias['headline'],bias['up'],bias['lean'],'|',fact['n'],fact['p'],'|',sc['rows'])
