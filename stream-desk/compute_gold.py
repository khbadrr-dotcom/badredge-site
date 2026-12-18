"""Build state-gold.json for the London gold desk overlay.
Usage: python3 compute_gold.py <xau-5m.json> <at ISO UTC> [out] [desk end HH:MM UTC, default 10:30]
Bars json = TradingView MCP get-ohlcv output (OANDA:XAUUSD, 5m, format=columns).
Days are TradingView trading days (roll 17:00 New York). Asia range = 00:00-07:00 UTC (7 pm-2 am NY in winter).
Bias ref = price at London open (08:00 UTC) vs yesterday's TV-day range/close (bias_table.json 'gold').
Asia Range Breakout odds are fixed from next_stats.py (17 Dec run): back inside within 1 h 65% of 63 days, typical run $10.6."""
import json,sys,datetime as dt
from zoneinfo import ZoneInfo
NY=ZoneInfo('America/New_York');UTC=dt.timezone.utc
ARB=(65,63,10.6)
d=json.load(open(sys.argv[1]))['bars'];B=list(zip(d['t'],d['o'],d['h'],d['l'],d['c']))
AT=dt.datetime.fromisoformat(sys.argv[2].replace('Z','+00:00')).timestamp()
out=sys.argv[3] if len(sys.argv)>3 else 'state-gold.json'
B=[b for b in B if b[0]+300<=AT]
def tvday(ts): return (dt.datetime.fromtimestamp(ts,NY)+dt.timedelta(hours=7)).date()
days={}
for b in B: days.setdefault(tvday(b[0]),[]).append(b)
keys=sorted(days);today=keys[-1];yd=days[keys[-2]]
yh=max(b[2] for b in yd);yl=min(b[3] for b in yd);yc=yd[-1][4]
def u(h,m=0): return dt.datetime(today.year,today.month,today.day,h,m,tzinfo=UTC).timestamp()
def hmny(ts): return dt.datetime.fromtimestamp(ts,NY).strftime('%-I:%M %p').lower().replace(':00','')
T=days[today];lon=u(8);opened=AT>=lon
ref=[b for b in T if b[0]<lon] if opened else T;px=ref[-1][4]
st='above_high' if px>yh else 'below_low' if px<yl else ('inside_above_close' if px>yc else 'inside_below_close')
tab=json.load(open('bias_table.json'))['gold'][st]
pre='Opened' if opened else 'Trading'
head={'above_high':f"{pre} above yesterday\u2019s high",'below_low':f"{pre} below yesterday\u2019s low",
 'inside_above_close':f"{pre} inside yesterday\u2019s range",'inside_below_close':f"{pre} inside yesterday\u2019s range"}[st]
dist=100*(px-yc)/yc
bias={'market':'Gold','headline':head,'up':tab['up'],'lean':abs(tab['up']-50)>tab['ci'],'above':tab['above'],
 'label':(f"Open to close \u00b7 {tab['n']} days" if opened else f"If London opens here \u00b7 {tab['n']} days"),
 'ref':f"Vs yesterday\u2019s close ({abs(dist):.1f}% {'above' if dist>=0 else 'below'}{' at London' if opened else ' now'})"}
asia=[b for b in T if u(0)<=b[0]<u(7)]
ah=max(b[2] for b in asia);al=min(b[3] for b in asia);ar=ah-al
done=AT>=u(7)
brk=None
for b in T:
    if b[0]>=u(7) and b[0]<u(12) and (b[4]>ah or b[4]<al): brk=b;break
if brk:
    up=brk[4]>ah;i=T.index(brk);after=T[i+1:i+13]
    back=next((x for x in after if al<=x[4]<=ah),None)
    sm=f"$ \u00b7 broke {'up' if up else 'down'} {hmny(brk[0])}"
    p=(f"Back inside {int((back[0]-brk[0])/60)} min later." if back else "Holding outside so far.")
    today_txt=(f"back inside in {int((back[0]-brk[0])/60)} min" if back else ("still outside" if AT<brk[0]+3600 else "stayed out 1 h"))
else:
    sm='$ \u00b7 no break yet' if done else '$ \u00b7 still forming'
    p=(f"Range {ah:,.1f} to {al:,.1f}. Watching for a 5-min close outside." if done else "The range is still being set.")
    today_txt='no break yet'
now=T[-1][4]
if brk and AT>=brk[0]+3600:
    if now<al: p+=f" Now ${al-now:.0f} under the Asia low" + (", below yesterday\u2019s low." if now<yl else ".")
    elif now>ah: p+=f" Now ${now-ah:.0f} over the Asia high" + (", above yesterday\u2019s high." if now>yh else ".")
    else: p+=" Now back inside the range."
fact={'h':'Asia range, 7 pm to 2 am NY','n':f"{ar:.1f}",'sm':sm,'p':p}
sc={'nm':'Asia Range Breakout','ev':'After the first 5-min close outside the Asia range in London hours.',
 'rows':[['Back inside within 1 h',f'{ARB[0]}% of {ARB[1]} days'],['Typical further run',f'${ARB[2]}'],['Today',today_txt]]}
DESK_END=u(*[int(x) for x in (sys.argv[4] if len(sys.argv)>4 else '10:30').split(':')])
ev=[('Asia range ends',u(7)),('London open',u(8)),('Desk ends',DESK_END)]
ev=[e for e in ev if e[1]>AT] or ev[-1:]
S={'asof':dt.datetime.fromtimestamp(AT,UTC).isoformat().replace('+00:00','Z'),'max_age_h':6,'desk':'Gold desk',
 'foot':'NY time. Odds from TradingView days, Dec 2025 to Dec 2026.','bias':bias,'fact':fact,'sc':sc,
 'events':[{'label':l,'utc':dt.datetime.fromtimestamp(t,UTC).isoformat().replace('+00:00','Z')} for l,t in sorted(ev,key=lambda x:x[1])],
 'check':{'yday_high':yh,'yday_low':yl,'yday_close':yc,'ref_price':px,'asia_high':ah,'asia_low':al,'state':st}}
json.dump(S,open(out,'w'),indent=1,ensure_ascii=False)
print(json.dumps(S['check']),'|',head,tab['up'],bias['lean'],'|',fact,'|',sc['rows'][2])
