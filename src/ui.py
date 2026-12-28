"""Presentation helpers for the Quant Lab Streamlit dashboard."""
from html import escape
import altair as alt
import pandas as pd
import streamlit as st

# These keys are intentionally kept for compatibility with app.py; every shade is muted.
C={'mint':'#397552','blue':'#48688C','amber':'#977D4D','red':'#AE5150',
   'purple':'#80728A','muted':'#6C7680','ink':'#25292E','grid':'#E0E5E9','panel':'#FFFFFF'}
PALETTE=[C['mint'],C['blue'],C['amber'],C['purple'],C['red'],C['muted']]
STRATEGIES=['Direction','Filtre risque','Buy & Hold','Cash','Moyenne mobile']
STRAT_COLORS=[C['blue'],C['mint'],C['amber'],C['muted'],C['purple']]

def apply_theme():
    st.html('''<style>
:root {--paper:#fff;--surface:#f5f7f9;--sidebar:#fafbfc;--line:#e1e5e8;--ink:#25292e;--muted:#6a747d;--accent:#48688c;}
.stApp {background:var(--paper);}
[data-testid="stHeader"] {background:#fff;border-bottom:1px solid #edf0f2;}
[data-testid="stSidebar"] {background:var(--sidebar);border-right:1px solid var(--line);box-shadow:none;}
[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {padding-top:.2rem;padding-bottom:1.2rem;}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {gap:.48rem;}
[data-testid="stSidebar"] .stRadio [role="radiogroup"] {gap:2px;width:100%;align-items:stretch;}
[data-testid="stSidebar"] .stRadio [role="radiogroup"] label {box-sizing:border-box;display:flex;width:100%;min-width:0;align-items:center;margin:0;min-height:32px;padding:.3rem .6rem;border-radius:5px;}
[data-testid="stSidebar"] .stRadio [role="radiogroup"] label:hover {background:#edf1f4;}
[data-testid="stSidebar"] .stRadio [role="radiogroup"] label:has(input:checked) {background:#e9eff5;}
[data-testid="stSidebar"] .stRadio [role="radiogroup"] label:has(input:checked) p {font-weight:620;color:#38546f;}
[data-testid="stSidebar"] .stRadio [role="radiogroup"] p {font-size:.87rem;}
[data-testid="stSidebar"] .stButton button {width:100%;font-size:.82rem;white-space:normal;}
/* Streamlit's fixed header is 3.75rem high. Reserve space even on small displays. */
[data-testid="stMainBlockContainer"] {max-width:1460px;padding:4.85rem 2.35rem 3rem!important;box-sizing:border-box;}
[data-testid="stMain"] {scroll-padding-top:4.85rem;}
.ql-header h1,h2,h3 {scroll-margin-top:4.85rem;}
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] {gap:1rem;}
[data-testid="stMainBlockContainer"] [data-testid="stColumn"] {min-width:0;box-sizing:border-box;}
/* During Streamlit reruns, do not display ghost widgets left by the previous page. */
[data-testid="stMainBlockContainer"] [data-testid="stElementContainer"][data-stale="true"] {visibility:hidden;}
h1,h2,h3 {letter-spacing:-.018em;color:var(--ink)!important;font-weight:570!important;}
h1 {font-size:1.95rem!important;line-height:1.22!important;}
h2 {font-size:1.3rem!important;}
h3 {font-size:1.02rem!important;font-weight:610!important;}
[data-testid="stMetric"] {background:transparent;border:0;border-bottom:1px solid var(--line);padding:.45rem .1rem .65rem;min-height:83px;box-shadow:none;}
[data-testid="stMetricLabel"] {min-height:2.4rem;max-width:100%;white-space:normal!important;align-items:flex-start;}
[data-testid="stMetricLabel"] p {color:#53616d!important;font-weight:500;font-size:.81rem!important;line-height:1.35;white-space:normal!important;overflow-wrap:anywhere;}
[data-testid="stMetricValue"] {font-weight:560!important;font-size:clamp(1.15rem,2vw,1.65rem)!important;color:var(--ink);font-variant-numeric:tabular-nums;letter-spacing:-.035em;}
[data-testid="stMetricValue"] {min-width:0;max-width:100%;}
[data-testid="stMetricValue"] > div {white-space:normal!important;overflow-wrap:anywhere;line-height:1.22;}
[data-testid="stMetricDelta"] {font-size:.8rem;font-weight:500;}
/* Keep metric separators aligned when some, but not all, values have deltas. */
[data-testid="stHorizontalBlock"]:has([data-testid="stMetricDelta"]) > [data-testid="stColumn"] [data-testid="stMetric"] {min-height:7.5rem;}
[data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) > [data-testid="stColumn"] [data-testid="stMetric"] {box-sizing:border-box;}
[data-testid="stVerticalBlockBorderWrapper"] {border:1px solid var(--line)!important;border-radius:7px!important;background:#fff;box-shadow:none;padding:.1rem;}
[data-testid="stDataFrame"] {border:1px solid var(--line);border-radius:5px;overflow:hidden;}
[data-testid="stExpander"] {border:1px solid var(--line);border-radius:6px;background:#fff;}
[data-testid="stTabs"] [role="tablist"] {gap:1rem;border-bottom:1px solid var(--line);}
[data-testid="stTabs"] button[role="tab"] {padding:.65rem .2rem;color:var(--muted);border-radius:0;}
[data-testid="stTabs"] button[aria-selected="true"] {color:var(--accent);font-weight:620;}
.stButton button,.stDownloadButton button {border-radius:6px;min-height:2.35rem;font-weight:540;box-shadow:none;}
.stButton button[kind="primary"] {background:#48688c;color:white;border:1px solid #48688c;}
.stButton button[kind="primary"]:hover {background:#395773;color:white;border-color:#395773;}
.stButton button[kind="secondary"],.stDownloadButton button {background:#fff;border:1px solid #d5dce2;color:#394753;}
.stButton button[kind="secondary"]:hover,.stDownloadButton button:hover {background:#eef3f7;border-color:#bccbd7;color:#34506b;}
[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] p {color:#5e6c77!important;opacity:1!important;line-height:1.45;}
[data-testid="stAlert"] {border-radius:6px;}
[data-testid="stSelectbox"] [data-baseweb="select"] > div,[data-testid="stMultiSelect"] [data-baseweb="select"] > div {border-radius:6px;background:#f4f6f8;border-color:#e0e5e9;}
.ql-brand {padding:.2rem 0 .7rem;border-bottom:1px solid var(--line);margin-bottom:.1rem;}
.ql-brand-title {color:#262e36;font-size:1.45rem;font-weight:650;letter-spacing:-.055em;line-height:1.1;}
.ql-brand-title span {font-weight:450;color:#5f7284;}
.ql-brand-sub {font-size:.75rem;color:#6c7781;margin-top:.45rem;}
.ql-header {display:flex;align-items:center;justify-content:space-between;gap:12px 24px;margin:0;padding:0 0 .85rem;border-bottom:1px solid var(--line);flex-wrap:wrap;min-width:0;}
.ql-header>div:first-child {flex:1;min-width:0;}
.ql-header h1 {margin:0 0 .25rem!important;padding:0!important;}
.ql-header p {margin:0!important;color:var(--muted)!important;font-size:.88rem;line-height:1.45;}
.ql-meta {font-size:.78rem;color:#53616d;line-height:1.55;text-align:right;flex:0 0 auto;max-width:100%;overflow-wrap:anywhere;}
.ql-meta strong {display:block;font-weight:610;color:#4a5d6a;font-size:.82rem;}
.ql-side-label {display:block;font-size:.77rem;color:#586773;font-weight:620;margin:.6rem 0 .22rem;line-height:1.4;}
.ql-source {border-top:1px solid var(--line);margin-top:.35rem;padding:.6rem 0;color:#747d84;font-size:.75rem;line-height:1.55;}
.ql-source-row {display:flex;justify-content:space-between;gap:6px;padding:.18rem 0;}
.ql-source-row strong {font-weight:600;color:#47535e;text-align:right;}
.ql-watch-sub {font-size:.7rem;color:#717b85;line-height:1.35;}
.ql-watch-quote {text-align:right;font-size:.82rem;line-height:1.3;font-variant-numeric:tabular-nums;min-width:0;overflow-wrap:normal;}
.ql-watch-quote strong {display:block;color:#29333b;font-weight:600;}
.ql-watch-quote small {font-size:.72rem;}
.ql-up {color:#397552;}
.ql-down {color:#ae5150;}
.ql-flat {color:#6c7680;}
.ql-market-hero {padding:.2rem 0 .15rem;margin:0;min-width:0;}
.ql-market-name {font-size:1.35rem;color:var(--ink);font-weight:560;letter-spacing:-.025em;line-height:1.3;}
.ql-market-ticker {font-size:.8rem;color:var(--muted);margin-top:.2rem;}
.ql-market-price {display:flex;align-items:baseline;gap:.95rem;flex-wrap:wrap;margin:.35rem 0 .2rem;font-variant-numeric:tabular-nums;}
.ql-market-price strong {font-size:2.15rem;font-weight:620;letter-spacing:-.05em;color:#222b31;}
.ql-market-price span {font-size:1rem;font-weight:540;}
.ql-market-date {font-size:.82rem;color:var(--muted);}
.ql-fact-grid {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0 1.5rem;margin:.2rem 0 .5rem;}
.ql-fact {display:flex;justify-content:space-between;align-items:baseline;gap:8px;border-bottom:1px solid #e7eaed;padding:.65rem 0;min-width:0;font-size:.81rem;}
.ql-fact span {color:var(--muted);}
.ql-fact span,.ql-fact strong {min-width:0;overflow-wrap:anywhere;}
.ql-fact strong {color:#34414a;font-weight:560;text-align:right;}
.st-key-price_panel {background:#f5f7f9;border-radius:9px;padding:1rem;box-sizing:border-box;min-width:0;}
.st-key-price_panel [data-testid="stVerticalBlock"] {gap:.72rem;}
.st-key-price_panel [data-testid="stHorizontalBlock"] {align-items:flex-end;}
.st-key-market_range [role="radiogroup"] {gap:.3rem .55rem;flex-wrap:wrap;align-items:center;}
.st-key-market_range [role="radiogroup"] label {box-sizing:border-box;min-height:35px;display:flex;align-items:center;border-radius:5px;padding:.35rem .4rem;margin:0;}
.st-key-market_range [role="radiogroup"] label:has(input:checked) {background:#e0e8f0;color:#38546f;}
.ql-signal {display:flex;align-items:center;gap:16px;background:#f6f3ec;border:1px solid #ebe4d7;border-left:3px solid #977d4d;border-radius:5px;padding:.85rem 1rem;margin:.15rem 0 .6rem;flex-wrap:wrap;}
.ql-signal.buy {background:#edf4ee;border-color:#dbeadd;border-left-color:#397552;}
.ql-signal.sell {background:#f9eeee;border-color:#efdddd;border-left-color:#ae5150;}
.ql-signal.wait {background:#f1f4f6;border-color:#e0e5e9;border-left-color:#6c7680;}
.ql-signal-status {font-size:1.45rem;font-weight:620;letter-spacing:-.025em;color:#77623b;min-width:92px;}
.ql-signal.buy .ql-signal-status {color:#2c6344;}
.ql-signal.sell .ql-signal-status {color:#974241;}
.ql-signal.wait .ql-signal-status {color:#52616d;font-size:1.1rem;}
.ql-signal-desc {flex:1 1 190px;min-width:0;color:var(--ink);overflow-wrap:anywhere;}
.ql-signal-desc b {display:block;font-weight:610;font-size:.92rem;margin-bottom:.18rem;}
.ql-signal-desc small {color:#65717a;line-height:1.45;display:block;font-size:.84rem;}
.ql-section-note {color:var(--muted);font-size:.82rem;line-height:1.5;margin:0 0 .15rem;}
.ql-rule {padding:.5rem 0;border-bottom:1px solid var(--line);font-size:.85rem;color:#45535d;}
.ql-rule strong {color:var(--ink);font-weight:620;}
@media (max-width:1100px) {
 [data-testid="stMainBlockContainer"] [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(4)):has([data-testid="stMetric"]) {flex-wrap:wrap!important;gap:.65rem 1rem;}
 [data-testid="stMainBlockContainer"] [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(4)):has([data-testid="stMetric"]) > [data-testid="stColumn"] {flex:0 0 calc(50% - .5rem)!important;width:calc(50% - .5rem)!important;}
}
@media(max-width:900px) {
 [data-testid="stMainBlockContainer"] {padding:4.85rem 1.1rem 2rem!important;}
 .ql-header h1 {font-size:1.65rem!important;}
 .ql-meta {text-align:left;flex:1 1 100%;}
 .ql-fact-grid {grid-template-columns:repeat(2,minmax(0,1fr));gap:0 .8rem;}
 .ql-market-price strong {font-size:1.9rem;}
}
@media(max-width:640px) {
 [data-testid="stMainBlockContainer"] [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(4)):has([data-testid="stMetric"]) > [data-testid="stColumn"] {flex:0 0 100%!important;width:100%!important;}
 .ql-fact-grid {grid-template-columns:1fr;}
 .ql-market-price {gap:.35rem .7rem;}
 .ql-signal {gap:.45rem;padding:.7rem .8rem;}
 .st-key-price_panel {padding:.65rem;}
 [data-testid="stMainBlockContainer"] {padding:4.85rem .8rem 1.5rem!important;}
}
</style>''')

def brand():
    st.sidebar.markdown('<div class="ql-brand"><div class="ql-brand-title">Quant <span>Lab</span></div><div class="ql-brand-sub">B07 · Portefeuille simulé</div></div>',unsafe_allow_html=True)

def side_label(label):
    st.sidebar.markdown(f'<div class="ql-side-label">{escape(label)}</div>',unsafe_allow_html=True)

def header(title,subtitle,mode,source_label):
    source='Source LIVE' if mode.startswith('LIVE') else 'DEMO · Hors réseau'
    st.markdown(f'<div class="ql-header"><div><h1>{escape(title)}</h1><p>{escape(subtitle)}</p></div><div class="ql-meta"><strong>{escape(source)}</strong>{escape(source_label)}</div></div>',unsafe_allow_html=True)

def sidebar_source(last,quality):
    st.sidebar.markdown(f'<div class="ql-source"><div class="ql-source-row"><span>Dernière séance</span><strong>{escape(str(last))}</strong></div><div class="ql-source-row"><span>Contrôle qualité</span><strong>{escape(str(quality))}</strong></div><div>Simulation · aucun ordre réel</div></div>',unsafe_allow_html=True)

def signal(order,title,detail):
    c={'BUY':'buy','SELL':'sell','HOLD':'hold'}.get(order,'wait')
    st.markdown(f'<div class="ql-signal {c}"><div class="ql-signal-status">{escape(order)}</div><div class="ql-signal-desc"><b>{escape(title)}</b><small>{escape(detail)}</small></div></div>',unsafe_allow_html=True)

def note(s):st.markdown(f'<div class="ql-section-note">{escape(s)}</div>',unsafe_allow_html=True)
def rule(strong,s):st.markdown(f'<div class="ql-rule"><strong>{escape(strong)}</strong> — {escape(s)}</div>',unsafe_allow_html=True)

def _change_class(value):
    return 'ql-up' if value>0 else 'ql-down' if value<0 else 'ql-flat'

def quote_header(name,ticker,frame):
    # Latest available observed close, not an intraday or future quote.
    current=float(frame.Close.iloc[-1])
    previous=float(frame.Close.iloc[-2]) if len(frame)>1 else current
    delta=current-previous
    change=delta/previous if previous else 0.
    date=frame.index[-1].strftime('%d/%m/%Y')
    desc=f'{delta:+.2f} $ ({change:+.2%})'
    st.markdown(f'<div class="ql-market-hero"><div class="ql-market-name">{escape(name)}</div><div class="ql-market-ticker">{escape(ticker)} · ETF · USD</div><div class="ql-market-price"><strong>{escape(money(current))}</strong><span class="{_change_class(delta)}">{escape(desc)} · Dernière séance</span></div><div class="ql-market-date">Cours de clôture du {date} · Données journalières</div></div>',unsafe_allow_html=True)

def facts(rows):
    content=''.join(f'<div class="ql-fact"><span>{escape(str(k))}</span><strong>{escape(str(v))}</strong></div>' for k,v in rows)
    st.markdown(f'<div class="ql-fact-grid">{content}</div>',unsafe_allow_html=True)

def watchlist(frames,on_select,area=None):
    area=area if area is not None else st.sidebar
    area.markdown('<div class="ql-side-label">Liste de suivi</div>',unsafe_allow_html=True)
    for ticker,frame in frames.items():
        if frame.empty:continue
        q=frame.tail(20).copy()
        close=float(q.Close.iloc[-1])
        prev=float(q.Close.iloc[-2]) if len(q)>1 else close
        change=close/prev-1 if prev else 0.
        x,y,z=area.columns([.85,1.1,1.25],gap='small',vertical_alignment='center')
        x.button(ticker,key='watch_'+ticker,on_click=on_select,args=(ticker,),width='stretch',help='Afficher '+ticker)
        trend_color=C['mint'] if q.Close.iloc[-1]>=q.Close.iloc[0] else C['red']
        lo,hi=float(q.Close.min()),float(q.Close.max())
        pad=max((hi-lo)*.12,abs(hi)*.0005,.01)
        chart=alt.Chart(q[['Close']].reset_index()).mark_line(color=trend_color,strokeWidth=1.45).encode(
            x=alt.X('Date:T',axis=None),y=alt.Y('Close:Q',axis=None,scale=alt.Scale(domain=[lo-pad,hi+pad],zero=False,nice=False))
        ).properties(height=32).configure_view(stroke=None).configure(background='transparent',padding=0)
        y.altair_chart(chart,theme=None,width='stretch')
        z.markdown(f'<div class="ql-watch-quote"><strong>{escape(money(close))}</strong><small class="{_change_class(change)}">{change:+.2%}</small></div>',unsafe_allow_html=True)
    area.caption('Clôture et variation · 20 séances')

def pct(x,d=2):
    try:return f'{float(x):.{d}%}' if pd.notna(x) else '—'
    except (TypeError,ValueError):return '—'
def money(x):
    try:return f'{float(x):,.2f} $' if pd.notna(x) else '—'
    except (TypeError,ValueError):return '—'
def number(x,d=2):
    try:return f'{float(x):,.{d}f}' if pd.notna(x) else '—'
    except (TypeError,ValueError):return '—'

def _style(chart,height):
    return (chart.properties(height=height)
        .configure(background='transparent',font='Arial, sans-serif')
        .configure_view(stroke=None)
        .configure_axis(domain=False,ticks=False,gridColor=C['grid'],gridOpacity=.9,labelColor=C['muted'],titleColor=C['muted'],
                        labelFontSize=11,titleFontSize=11,titlePadding=10,labelPadding=7)
        .configure_legend(labelColor=C['ink'],titleColor=C['muted'],orient='top',titleFontSize=11,labelFontSize=12,symbolStrokeWidth=3,padding=5))

def timeline(frame,columns,labels=None,colors=None,title='',fmt=',.2f',height=265,zero=False,dashed=None):
    """Interactive line chart with actual date and named series; no invented values."""
    df=frame.copy()
    if df.index.name!='Date':df.index.name='Date'
    raw=df.loc[:,columns].reset_index().melt('Date',var_name='Série',value_name='Valeur')
    labels=labels or columns;colors=colors or PALETTE[:len(columns)]
    raw['Série']=raw['Série'].map(dict(zip(columns,labels)));domain=list(labels)
    color=alt.Color('Série:N',scale=alt.Scale(domain=domain,range=colors),legend=alt.Legend(title=None))
    x=alt.X('Date:T',title=None,axis=alt.Axis(format='%d/%m/%y',labelOverlap='greedy',tickCount=7,grid=False))
    y=alt.Y('Valeur:Q',title=title,scale=alt.Scale(zero=zero),axis=alt.Axis(format=fmt))
    base=alt.Chart(raw).encode(x=x,y=y,color=color,tooltip=[alt.Tooltip('Date:T',title='Date',format='%d/%m/%Y'),alt.Tooltip('Série:N'),alt.Tooltip('Valeur:Q',title=title or 'Valeur',format=fmt)])
    line=base.mark_line(strokeWidth=1.7)
    if dashed and dashed in domain:
        line=line.encode(strokeDash=alt.StrokeDash('Série:N',scale=alt.Scale(domain=domain,range=[[6,3] if x==dashed else [1,0] for x in domain]),legend=None))
    st.altair_chart(_style(line.interactive(),height),theme=None,width='stretch')

def market_chart(frame,kind='Aire',adjusted=False,show_ma=False):
    field='Adj Close' if adjusted else 'Close'
    values=frame[[field,'Open','High','Low','Close','MM20']].copy()
    # Deduplicate Close when this is the selected series.
    values=values.loc[:,~values.columns.duplicated()].reset_index().rename(columns={field:'Cours'})
    values['Variation']=values['Cours'].pct_change()
    start,end=float(values.Cours.iloc[0]),float(values.Cours.iloc[-1])
    color=C['mint'] if end>=start else C['red']
    low=float(values['Low'].min()) if kind=='Chandeliers' else float(values.Cours.min())
    high=float(values['High'].max()) if kind=='Chandeliers' else float(values.Cours.max())
    if show_ma and values.MM20.notna().any():
        low=min(low,float(values.MM20.min()));high=max(high,float(values.MM20.max()))
    padding=max((high-low)*.08,abs(high)*.001,.01)
    domain=[low-padding,high+padding]
    x=alt.X('Date:T',title=None,axis=alt.Axis(format='%d/%m/%y',tickCount=7,grid=False,labelOverlap='greedy'))
    y=alt.Y('Cours:Q',title='USD',scale=alt.Scale(domain=domain,zero=False),axis=alt.Axis(format=',.2f'))
    tip=[alt.Tooltip('Date:T',format='%d/%m/%Y',title='Séance'),alt.Tooltip('Cours:Q',title='Clôture',format=',.2f')]
    b=alt.Chart(values).encode(x=x)
    layers=[]
    if kind=='Chandeliers':
        # Raw OHLC prices only; adjusted OHLC would require adjusting every field consistently.
        candle_color=alt.condition('datum.Cours >= datum.Open',alt.value(C['mint']),alt.value(C['red']))
        w=b.mark_rule().encode(y=alt.Y('Low:Q',scale=alt.Scale(domain=domain,zero=False),title='USD'),y2='High:Q',color=candle_color)
        body=b.mark_bar(size=5).encode(y=alt.Y('Open:Q',scale=alt.Scale(domain=domain,zero=False),title='USD'),y2='Cours:Q',color=candle_color,tooltip=tip+[alt.Tooltip('Open:Q',title='Ouverture',format=',.2f'),alt.Tooltip('High:Q',title='Plus haut',format=',.2f'),alt.Tooltip('Low:Q',title='Plus bas',format=',.2f')])
        layers.extend([w,body])
    else:
        if kind=='Aire':
            layers.append(b.mark_area(color=color,opacity=.13).encode(y=y,y2=alt.datum(domain[0])))
        layers.append(b.mark_line(color=color,strokeWidth=2.0).encode(y=y,tooltip=tip))
        hover=alt.selection_point(fields=['Date'],nearest=True,on='pointerover',empty=False,clear='pointerout')
        points=b.mark_point(opacity=0).encode(y=y,tooltip=tip).add_params(hover)
        focus=b.mark_rule(color='#a0aab3',strokeDash=[3,3]).encode(tooltip=tip).transform_filter(hover)
        dot=b.mark_point(color=color,filled=True,size=45).encode(y=y).transform_filter(hover)
        layers.extend([points,focus,dot])
    if show_ma:
        layers.append(b.mark_line(color=C['blue'],strokeWidth=1.6,strokeDash=[5,3]).encode(y=alt.Y('MM20:Q',title='USD',scale=alt.Scale(domain=domain,zero=False)),tooltip=[alt.Tooltip('Date:T',format='%d/%m/%Y'),alt.Tooltip('MM20:Q',title='Moyenne mobile 20 j',format=',.2f')]))
    chart=alt.layer(*layers)
    st.altair_chart(_style(chart,305),theme=None,width='stretch')


def bars(df,ycol,title,color=None,height=220,fmt=',.2f',negative=False):
    q=df[[ycol]].reset_index()
    if q.columns[0]!='Date':q=q.rename(columns={q.columns[0]:'Date'})
    marks=alt.Chart(q).mark_bar(opacity=.9).encode(
        x=alt.X('Date:T',title=None,axis=alt.Axis(format='%d/%m/%y',labelOverlap='greedy',tickCount=6,grid=False)),
        y=alt.Y(f'{ycol}:Q',title=title,axis=alt.Axis(format=fmt)),tooltip=[alt.Tooltip('Date:T',format='%d/%m/%Y'),alt.Tooltip(f'{ycol}:Q',title=title,format=fmt)],
        color=alt.condition(f'datum["{ycol}"] >= 0',alt.value(C['mint']),alt.value(C['red'])) if negative else alt.value(color or C['blue']))
    st.altair_chart(_style(marks.interactive(),height),theme=None,width='stretch')

def ranked(frame,category,value,title,fmt='.4f',height=290,good='min'):
    d=frame[[category,value]].dropna().copy()
    if d.empty:return
    d['Meilleur']=d[value]==(d[value].min() if good=='min' else d[value].max())
    chart=alt.Chart(d).mark_bar(cornerRadiusEnd=0).encode(y=alt.Y(f'{category}:N',sort=alt.SortField(value,order='ascending' if good=='min' else 'descending'),title=None,axis=alt.Axis(grid=False)),
        x=alt.X(f'{value}:Q',title=title,axis=alt.Axis(format=fmt),scale=alt.Scale(zero=True)),
        color=alt.condition('datum.Meilleur',alt.value(C['mint']),alt.value(C['blue'])),
        tooltip=[alt.Tooltip(f'{category}:N'),alt.Tooltip(f'{value}:Q',title=title,format=fmt)])
    st.altair_chart(_style(chart,height),theme=None,width='stretch')

def display(frame,percent_cols=(),money_cols=(),renames=None,height=None,key=None):
    """Display a copy, correctly convert fractional values to %; raw exports stay raw."""
    d=frame.copy();mapping={}
    for col in percent_cols:
        if col in d:
            d[col]=pd.to_numeric(d[col],errors='coerce')*100
            mapping[col]=st.column_config.NumberColumn(format='%.3f %%')
    for col in money_cols:
        if col in d:mapping[col]=st.column_config.NumberColumn(format='$%.2f')
    for col in ['Date','date','signal_date','execution_date']:
        if col in d and not d[col].empty:
            dates=pd.to_datetime(d[col],errors='coerce')
            if dates.notna().sum()==d[col].notna().sum():
                d[col]=dates.dt.date
                mapping[col]=st.column_config.DateColumn(format='DD/MM/YYYY')
    if renames:
        d=d.rename(columns=renames);mapping={renames.get(k,k):v for k,v in mapping.items()}
    args=dict(hide_index=True,width='stretch',column_config=mapping)
    if height is not None:args['height']=height
    if key:args['key']=key
    return st.dataframe(d,**args)

def download(frame,name,filename,key):
    st.download_button(name,frame.to_csv(index=False).encode(),file_name=filename,mime='text/csv',key=key)
