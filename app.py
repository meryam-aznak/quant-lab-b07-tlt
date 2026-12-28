"""QUANT LAB B07 | Streamlit dashboard. Scientific computation and journals remain unchanged."""
from pathlib import Path
import argparse
import json
import subprocess
import sys
import pandas as pd
import streamlit as st
from src.strategy import config
from src.final_pipeline import SNAP,ROOT,run as run_backtest
from src.live_signal import forecast_status,preview,market_clock
from src import ui

st.set_page_config(page_title='Quant Lab B07 | TLT',layout='wide',initial_sidebar_state='expanded')
ui.apply_theme()
ui.brand()
LABELS={'Overview':'Vue d’ensemble','Market Data':'Marché','Model Laboratory':'Laboratoire scientifique','Risk Management':'Risque','Trading Strategy':'Stratégie de trading','Backtesting':'Backtesting','Paper Trading':'Simulation virtuelle'}
VIEWS=['Overview','Market Data','Model Laboratory','Risk Management','Trading Strategy','Backtesting','Paper Trading']
SUBTITLES={
    'Overview':'Comprendre les données, la prévision et le signal de simulation.',
    'Market Data':'Cours, rendements et volumes de TLT et SPY.',
    'Model Laboratory':'Prévisions, erreurs et configurations de modèles.',
    'Risk Management':'Volatilité conditionnelle, VaR et dépassements.',
    'Trading Strategy':'Décision simulée pour la prochaine ouverture NYSE.',
    'Backtesting':'Performance historique nette de coûts, à capital initial identique.',
    'Paper Trading':'Signaux prospectifs et suivi du portefeuille virtuel.'
}
ui.side_label('Navigation')
view=st.sidebar.radio('Navigation',VIEWS,label_visibility='collapsed',key='nav_view',width='stretch',format_func=lambda v:LABELS[v])
ui.side_label('Données de marché')
mode=st.sidebar.radio('Source',['DEMO (hors réseau)','LIVE (actualisation)'],label_visibility='collapsed',width='stretch')
refresh_slot=st.sidebar.container()
watchlist_slot=st.sidebar.container()
advanced_slot=st.sidebar.container()
cfg=config()
FROZEN=ROOT/'reports/D02'/SNAP
PAPER_STATE=ROOT/'reports/D08/prospectif/state.json'
report=FROZEN
live_report=None
historical_models=ROOT/'reports/final'
historical_output=ROOT/'reports'

if mode.startswith('LIVE'):
    from src.data import run,latest_live_report
    if refresh_slot.button('Actualiser les données',type='primary',width='stretch'):
        try:
            with st.spinner('Téléchargement et audit des séances TLT / SPY…'):
                r=run(argparse.Namespace(mode='update'))
                quality=json.loads((r/'qualite.json').read_text(encoding='utf-8'))
                if quality['status']!='validated':
                    st.sidebar.error('Acquisition bloquée par le contrôle qualité. Aucun nouveau signal.')
                    # Do not silently select a failed acquisition.
                    st.session_state.pop('live_report',None)
                else:
                    st.session_state['live_report']=str(r)
                    st.sidebar.success('Données validées.')
        except Exception as exc:st.sidebar.error(str(exc))
    if 'live_report' not in st.session_state:
        latest=latest_live_report()
        if latest is not None:st.session_state['live_report']=str(latest)
    if 'live_report' in st.session_state:
        candidate=Path(st.session_state['live_report'])
        if (candidate/'qualite.json').exists() and latest_live_report()==candidate:live_report=candidate;report=candidate
        else:st.session_state.pop('live_report',None)
    if advanced_slot.button('Recalculer D03–D06',disabled=live_report is None,width='stretch',help='Recalcule les rapports historiques et comparatifs. Non requis pour la prévision prospective quotidienne.'):
        try:
            from src.refresh import evaluate_report
            with st.spinner('Recalcul des modèles et du backtest, quelques minutes…'):
                model_path=evaluate_report(report);run_backtest(report,model_path,model_path)
            st.sidebar.success('Rapports recalculés.')
        except Exception as exc:st.sidebar.error(str(exc))
else:
    refresh_slot.caption('Snapshot enregistré · Hors réseau')

def read(path,**kwargs):
    if not path.exists():
        st.warning(f'Fichier de résultats absent : {path.name}')
        return pd.DataFrame()
    return pd.read_csv(path,**kwargs)

def raw_export(path,label,key):
    if path.exists():
        st.download_button(label,path.read_bytes(),file_name=path.name,mime='text/csv',key=key)

def table(path,label,percent=(),renames=None,key=None,height=None,money=()):
    if not path.exists():
        st.info(f'Résultats non disponibles : {path.name}');return pd.DataFrame()
    d=pd.read_csv(path)
    ui.display(d,percent_cols=percent,renames=renames,money_cols=money,height=height,key=(key or path.stem)+'_table')
    raw_export(path,'Exporter '+label,(key or str(path))+'_download')
    return d

# Explicit academic fallback when live reports have not been recalculated.
live_model_root=ROOT/'reports/live'/report.name/'tuning'
if live_report is not None and (live_model_root/'D03/comparaison_validation.csv').exists() and (live_model_root/'D05/previsions.csv').exists() and (live_model_root/'D04/previsions_risque.csv').exists():
    historical_models=live_model_root
if live_report is not None and (live_model_root/'D06/journal.csv').exists() and (live_model_root/'D06/comparaison.csv').exists():
    historical_output=live_model_root

quality=json.loads((report/'qualite.json').read_text(encoding='utf-8'))
summary=quality.get('source',{})
session_label=summary.get('last_expected_session')
if not session_label and (report/'series_synchronisees.csv').exists():
    session_label=str(pd.read_csv(report/'series_synchronisees.csv',usecols=['Date']).Date.iloc[-1])
qlabel={'validated':'Validée','blocked':'Bloquée','review':'À vérifier'}.get(quality['status'],quality['status'])
def load_watchlist(report_path):
    result={}
    for item in ('TLT','SPY'):
        try:
            frame=pd.read_csv(report_path/f'{item.lower()}_clean.csv',parse_dates=['Date']).set_index('Date').sort_index()
            if not frame.empty:result[item]=frame
        except (OSError,ValueError,KeyError):
            continue
    return result

market_frames=load_watchlist(report)
def select_watchlist(ticker):
    st.session_state['nav_view']='Market Data'
    st.session_state['market_ticker']=ticker
ui.watchlist(market_frames,select_watchlist,watchlist_slot)
ui.sidebar_source(session_label or '—',qlabel)

ui.header(LABELS[view],SUBTITLES[view],mode,('Clôture '+str(session_label)) if live_report is not None else 'Snapshot gelé')
st.caption('Source : '+str(summary.get('source','Yahoo Finance via yfinance'))+' · Acquisition UTC : '+str(summary.get('acquired_at_utc','non précisée'))+' · Dernière clôture : '+str(session_label)+' · Données journalières, pas de cotation garantie en continu.')
if mode.startswith('LIVE') and live_report is None:
    st.info('Aucun nouveau snapshot LIVE validé. Les résultats historiques gelés restent consultables; aucune nouvelle prévision ne sera inventée.')

def historical_context(kind='models'):
    base=historical_models if kind=='models' else historical_output
    is_frozen=base in [ROOT/'reports/final',ROOT/'reports']
    text='Résultats académiques gelés • 02/01/2025 – 30/10/2026' if is_frozen else 'Rapport recalculé sur le snapshot LIVE • test académique jusqu’au 30/10/2026'
    ui.note(text)
    if mode.startswith('LIVE') and is_frozen:st.caption('Les nouveaux résultats historiques du snapshot LIVE n’ont pas été recalculés. Le signal prospectif utilise indépendamment les données validées et le modèle gelé.')

def current_state():
    if PAPER_STATE.exists():return json.loads(PAPER_STATE.read_text(encoding='utf-8'))
    return dict(cash=cfg['capital'],shares=0.,pending=None,journal=[])

@st.cache_data(show_spinner=False)
def calculate_forecast(report_path,fingerprint):
    from src.paper import next_prediction
    from src.live_signal import validated_snapshot
    return next_prediction(validated_snapshot(Path(report_path)))

def saved_signal(state,clock,compact=False):
    pending=state.get('pending')
    if not pending:return
    opening=pd.Timestamp(pending['market_open_utc'])
    with (st.expander('Signal prospectif enregistré — détails',expanded=False) if compact else st.container(border=True)):
        if not compact:
            st.subheader('Signal prospectif enregistré')
            if clock['now']>=opening:st.warning('Ouverture passée : signal conservé, en attente du règlement par les données réelles.')
            else:st.success('Signal sauvegardé avant l’ouverture NYSE.')
        a,b,c=st.columns(3)
        a.metric('Date du signal',pending['signal_date'])
        b.metric('Séance visée',pending['execution_date'])
        c.metric('Exposition cible',ui.pct(pending['target_weight']))
        st.caption(f"Créé : {pending['created_at_utc']} · Ouverture : {opening.tz_convert('America/New_York').strftime('%d/%m/%Y %H:%M %Z')}")
        if not compact:st.write(f"Rendement prévu : **{ui.pct(pending['mean_forecast'],4)}** · {pending['reason']}")

def upcoming_card(strategy,state):
    st.subheader('Prochaine séance de marché')
    clock=market_clock()
    a,b,c=st.columns(3)
    a.metric('Aujourd’hui (date locale)',str(pd.Timestamp.now().date()))
    b.metric('Clôture requise',clock['required_date'])
    c.metric('Prochaine ouverture NYSE',clock['execution_date'])
    st.caption(f"Date à New York : {clock['today']} · Ouverture {clock['opening'].tz_convert('America/New_York').strftime('%d/%m/%Y %H:%M %Z')} · Prévision à un pas uniquement")
    if not mode.startswith('LIVE'):
        ui.signal('DEMO','Prévision prospective désactivée','Passez à LIVE pour calculer une nouvelle prévision. Les données historiques restent disponibles.')
        return
    try:
        status=forecast_status(live_report,state=state)
        if not status['ready']:
            ui.signal('WAIT','Dernière clôture requise indisponible',status['reason']+' Actualisez après clôture + 30 minutes, ou dès disponibilité du fournisseur.')
            st.caption('Dernière clôture disponible : '+str(status['snapshot_date'] or 'non actualisée'))
            return
        from src.data import sha256
        with st.spinner('Calcul du signal prospectif…'):
            forecast=preview(live_report,strategy,state,forecaster=lambda data:calculate_forecast(str(live_report),sha256(live_report/'series_synchronisees.csv')))
        if not forecast['ready']:st.warning(forecast['reason']);return
        order=forecast['order']
        if order=='HOLD' and state.get('shares',0)==0 and forecast['target_weight']==0 and not forecast.get('saved',False): order='WAIT'
        action_text={'WAIT':'Attendre en liquidités','BUY':'Augmenter la position TLT','SELL':'Réduire la position TLT','HOLD':('Rester en liquidités' if state.get('shares',0)==0 and forecast['target_weight']==0 else 'Conserver la position actuelle')}.get(order,'Ordre non déterminé')
        ui.signal(order,action_text+' · '+strategy,forecast['reason'])
        a,b,c,d=st.columns(4)
        a.metric('Ordre indicatif (simulation)',order)
        b.metric('Rendement prévu',ui.pct(forecast['mean_forecast'],4))
        c.metric('Risque VaR 95 %',ui.pct(forecast['VaR95'],4))
        d.metric('Exposition cible',ui.pct(forecast['target_weight']))
        e,f=st.columns(2);e.metric('Volatilité prévue',ui.pct(forecast['volatility'],3));f.metric('Expected Shortfall 95 %',ui.pct(forecast['ES95'],3))
        st.caption('Modèle de référence : ARIMA + GARCH. Le classement statistique ne modifie pas le protocole B07-v1.')
        st.caption('Clôture disponible : '+str(status['snapshot_date'] or '—')+' · Seuil aller-retour : '+ui.pct(cfg['round_trip_threshold'])+' · Ordre indicatif par rapport au compte virtuel actuel.')
        if forecast['saved'] and strategy=='Filtre risque':st.success('Signal déjà enregistré pour cette prochaine séance.')
        elif strategy!='Filtre risque':st.caption('Seule la stratégie Filtre risque est enregistrée dans le journal prospectif D08.')
    except Exception as exc:st.warning(f'Prévision indisponible : {exc}')

def range_slice(frame,preset):
    if frame.empty or preset=='Tout':return frame
    days={'1 sem.':7,'1 mois':31,'3 mois':92,'6 mois':183,'1 an':365,'5 ans':1826}.get(preset,365)
    return frame.loc[frame.index.max()-pd.Timedelta(days=days):]

if view=='Overview':
    st.caption('Simulation pédagogique uniquement. Aucune connexion à un courtier.')
    state=current_state()
    df=market_frames.get('TLT',pd.DataFrame())
    if not df.empty:
        change=df.Close.pct_change().iloc[-1]
        a,b,c=st.columns(3)
        a.metric('TLT · dernière clôture brute',ui.money(df.Close.iloc[-1]),ui.pct(change))
        b.metric('Liquidités virtuelles',ui.money(state['cash']))
        c.metric('Exposition actuelle',ui.pct(state['shares']*df.Close.iloc[-1]/(state['cash']+state['shares']*df.Close.iloc[-1])))
    st.subheader('Quel signal pour la prochaine séance ?')
    selected=json.loads((ROOT/'reports/final/D05/configuration.json').read_text())['champion_validation']
    ext=ROOT/'reports/extensions_v2/configuration.json'
    if ext.exists():selected=json.loads(ext.read_text())['champion_validation']
    st.caption(f'Meilleur modèle en validation : {selected}. Référence D08 gelée : ARIMA + GARCH.')
    choice=st.radio('Approche',['Référence scientifique B07-v1','Modèle prédictif automatique (indicatif)'],horizontal=True)
    with st.container(border=True):
        if choice.startswith('Référence'):
            if not mode.startswith('LIVE'):
                ui.signal('WAIT','Mode démo','Actualisez les données en mode LIVE. Aucun nouveau signal prospectif ne sera créé en mode démo.')
                st.caption('Les résultats historiques restent accessibles dans les autres pages.')
            else: upcoming_card('Filtre risque',state)
        elif not mode.startswith('LIVE') or live_report is None:
            ui.signal('WAIT','Données LIVE nécessaires','Le modèle automatique est indicatif et ne modifie jamais le journal D08.')
        elif not ext.exists():
            st.info('Recalculez l’expérience complémentaire avec python -m src.extension.')
        else:
            try:
                from src.extension import automatic_preview
                with st.spinner('Calcul du modèle validé…'):
                    result=automatic_preview(live_report,state)
                if not result['ready']:
                    ui.signal('WAIT','Attendre la clôture requise',result['reason'])
                else:
                    action=result['order']
                    if action=='HOLD' and result['target_weight']==0 and state['shares']==0:action='WAIT'
                    label={'BUY':'Augmenter l’exposition','SELL':'Réduire l’exposition','HOLD':'Conserver','WAIT':'Rester liquide'}[action]
                    ui.signal(action,label,result['reason'])
                    a,b,c=st.columns(3);a.metric('Rendement prévu',ui.pct(result['mean_forecast'],4));b.metric('Exposition cible',ui.pct(result['target_weight']));c.metric('Volatilité',ui.pct(result['volatility'],3))
                    a,b=st.columns(2);a.metric('VaR 95 %',ui.pct(result['VaR95'],3));b.metric('Expected Shortfall 95 %',ui.pct(result['ES95'],3))
                    st.caption(f"Modèle : {result['model']} · risque commun ARIMA/GARCH · séance : {result['execution_date']}")
            except Exception as exc:ui.signal('WAIT','Calcul indisponible',str(exc))
        st.caption('BUY = augmenter · SELL = réduire · HOLD = conserver · WAIT = attendre. Aucun ordre réel.')
    if not df.empty:
        st.subheader('Évolution récente de TLT')
        ui.timeline(df.tail(90),['Close'],['Clôture brute'],[ui.C['blue']],title='USD',fmt=',.2f',height=280)
    with st.expander('Comment fonctionne la décision ?'):
        st.write('Le modèle estime la variation de la prochaine séance. Si la hausse prévue couvre les coûts estimés aller-retour (0,20 %), le moteur peut proposer une exposition virtuelle, plafonnée par le risque. La prévision n’est pas une garantie.')
        st.write('Le modèle automatique est une estimation séparée. Le journal prospectif B07-v1 reste gelé et ne change pas de modèle.')

elif view=='Market Data':
    assets={'TLT':'iShares 20+ Year Treasury Bond ETF','SPY':'SPDR S&P 500 ETF Trust'}
    quote_col,instrument_col=st.columns([2.15,1],vertical_alignment='center',gap='large')
    ticker=instrument_col.selectbox('Instrument',['TLT','SPY'],key='market_ticker')
    df=market_frames.get(ticker,pd.DataFrame()).copy()
    if df.empty:st.warning('Pas de données exploitables.');st.stop()
    df['Rendement']=df['Adj Close'].pct_change()
    df['MM20Adj']=df['Adj Close'].rolling(20).mean()
    df['MM20Close']=df['Close'].rolling(20).mean()
    with quote_col:
        ui.quote_header(assets[ticker],ticker,df)

    with st.container(border=False,key='price_panel'):
        style_col,price_col,indicator_col=st.columns([1,1,1.05],vertical_alignment='bottom')
        kind=style_col.selectbox('Graphique',['Aire','Courbe','Chandeliers'],key='market_chart_kind')
        price_type=price_col.selectbox('Prix',['Clôture','Ajusté'],key='market_price_type',disabled=kind=='Chandeliers')
        show_ma=indicator_col.checkbox('MM 20 j',value=False,key='market_ma',help='Afficher la moyenne mobile sur 20 séances.')
        adjusted=price_type=='Ajusté' and kind!='Chandeliers'
        preset=st.radio('Période',['1 sem.','1 mois','3 mois','6 mois','1 an','5 ans','Tout','Personnalisé'],
                        index=2,horizontal=True,key='market_range',label_visibility='collapsed')
        if preset=='Personnalisé':
            dates=st.date_input('Du / au',(df.index.min().date(),df.index.max().date()),min_value=df.index.min().date(),max_value=df.index.max().date())
            p=df.loc[str(dates[0]):str(dates[1])] if len(dates)==2 else df.iloc[:0]
        else:p=range_slice(df,preset)
        if p.empty:st.info('Aucune séance dans la période sélectionnée.');st.stop()
        p=p.assign(MM20=p.MM20Adj if adjusted else p.MM20Close)
        ui.market_chart(p,kind=kind,adjusted=adjusted,show_ma=show_ma)
        field='Adj Close' if adjusted else 'Close'
        shown_return=p[field].iloc[-1]/p[field].iloc[0]-1
        st.caption(f"{p.index.min():%d/%m/%Y} – {p.index.max():%d/%m/%Y} · Variation affichée : {shown_return:+.2%} · {'Cours ajustés' if adjusted else 'Cours de clôture bruts'}"+(' · Ligne pointillée : moyenne mobile 20 séances' if show_ma else ''))

    tab_overview,tab_history,tab_quality=st.tabs(['Aperçu','Historique & export','Qualité des données'])
    with tab_overview:
        last=df.iloc[-1]
        week52=df.loc[df.index.max()-pd.Timedelta(days=365):]
        ui.facts([
            ('Ouverture',ui.money(last.Open)),('Plus haut',ui.money(last.High)),('Plus bas',ui.money(last.Low)),
            ('Volume dernière séance',f'{last.Volume:,.0f}'),
            ('Plus haut sur 1 an',ui.money(week52.High.max())),('Plus bas sur 1 an',ui.money(week52.Low.min()))
        ])
        a,b,c,d=st.columns(4)
        a.metric(f'{ticker} • Prix ajusté',ui.money(p['Adj Close'].iloc[-1]))
        b.metric('Variation ajustée de la période',ui.pct(p['Adj Close'].iloc[-1]/p['Adj Close'].iloc[0]-1))
        c.metric('Volatilité annualisée',ui.pct(p.Rendement.std()*252**.5))
        d.metric('Séances sélectionnées',f'{len(p):,}')
        left,right=st.columns(2)
        with left:
            st.subheader('Rendements journaliers')
            ui.bars(p,'Rendement','Rendement',fmt='.1%',negative=True,height=190)
        with right:
            st.subheader('Volume échangé')
            ui.bars(p,'Volume','Volume (titres)',fmt='.2s',color=ui.C['blue'],height=190)
        st.caption('Rendements ajustés; volatilité annualisée sur 252 séances.')
    with tab_history:
        st.subheader('Cours OHLCV — période sélectionnée')
        data=p[['Open','High','Low','Close','Adj Close','Volume']].reset_index()
        ui.display(data.sort_values('Date',ascending=False),height=380,renames={'Open':'Ouverture','High':'Plus haut','Low':'Plus bas','Close':'Clôture','Adj Close':'Clôture ajustée'})
        ui.download(data,'Exporter la sélection OHLCV',f'{ticker}.csv','market_export')
    with tab_quality:
        cols=st.columns(3);cols[0].metric('Statut audit',qlabel);cols[1].metric('Séances communes',quality.get('synchronisation',{}).get('common_sessions','—'))
        an=read(report/'anomalies_apres.csv');cols[2].metric('Anomalies après audit',len(an))
        st.json(summary,expanded=False);st.json(quality,expanded=False)
        raw_export(report/'series_synchronisees.csv','Exporter TLT / SPY synchronisés','synch')

elif view=='Model Laboratory':
    historical_context('models')
    d3=historical_models/'D03';d5=historical_models/'D05'
    if not mode.startswith('LIVE') and st.button('Réentraîner sur snapshot gelé',help='Plusieurs minutes. Recalcule D03–D06 sans réseau.',width='content'):
        try:
            with st.spinner('Réentraînement hors réseau…'):subprocess.run([sys.executable,'-m','src.reproduce'],cwd=ROOT,check=True)
            st.success('Résultats recalculés.')
        except Exception as exc:st.error(str(exc))
    scorepath=d5/'comparaison_academique.csv'
    if not scorepath.exists():scorepath=d5/'comparaison.csv'
    scores=read(scorepath)
    if scores.empty:st.stop()
    f=read(d5/'previsions.csv',parse_dates=['Date'])
    if f.empty:st.stop()
    # Recompute academic scores from identically dated predictions for strict test / validation views.
    def evaluation(split):
        a=f[f.split=='validation'] if split=='validation' else f[(f.Date>=cfg['test_start'])&(f.Date<=cfg['test_end'])]
        rows=[]
        for name,g in a.groupby('model'):
            e=g.actual-g.prediction
            rows.append({'Modèle':name,'MAE':e.abs().mean(),'RMSE':(e.pow(2).mean())**.5,
                         'Direction (%)':100*((g.actual.gt(0)==g.prediction.gt(0)) & (g.actual.lt(0)==g.prediction.lt(0))).mean()})
        return pd.DataFrame(rows)
    test_eval=evaluation('test');val_eval=evaluation('validation')
    champion=val_eval.loc[val_eval.RMSE.idxmin()]
    best=test_eval.loc[test_eval.RMSE.idxmin()]
    a,b,c,d=st.columns(4)
    a.metric('Modèle #1 en validation',champion['Modèle'])
    b.metric('RMSE validation',ui.pct(champion.RMSE,4))
    c.metric('RMSE minimale au test',ui.pct(best.RMSE,4))
    d.metric('Modèles comparés',len(test_eval))
    st.caption('Sélection des configurations sur validation; évaluation hors échantillon sur test.')
    charttab,detailtab,trialtab=st.tabs(['Comparaison des modèles','Prévisions et résidus','Hyperparamètres'])
    with charttab:
        split=st.selectbox('Échantillon à comparer',['Test académique 2025–2026','Validation 2023–2024'],key='model_split')
        score=test_eval if split.startswith('Test') else val_eval
        p=score.copy();p['RMSE (%)']=p.RMSE*100
        left,right=st.columns([1.08,1])
        with left:
            with st.container(border=True):
                st.subheader('RMSE par modèle')
                ui.ranked(p,'Modèle','RMSE (%)','RMSE (%)',fmt='.4f',height=300)
                st.caption('Plus l’erreur RMSE est faible, meilleure est la précision sur cet échantillon.')
        with right:
            with st.container(border=True):
                st.subheader('Scores des modèles')
                ui.display(score.sort_values('RMSE'),percent_cols=['MAE','RMSE'],height=325)
        with st.expander('Économétrie : résultats D03 par période'):
            a,b=st.columns(2)
            with a:st.markdown('**Validation**');table(d3/'comparaison_validation.csv','validation D03',percent=['MAE','RMSE'],renames={'Unnamed: 0':'Modèle'},key='d03val')
            with b:st.markdown('**Test**');table(d3/'comparaison_test.csv','test D03',percent=['MAE','RMSE'],renames={'Unnamed: 0':'Modèle'},key='d03test')
        raw_export(scorepath,'Exporter comparatif détaillé','allmodels')
        with st.expander('Scores complets issus du rapport D05'):
            ui.display(scores,percent_cols=['MAE','RMSE'],height=300)
    with detailtab:
        avail=sorted(f.model.unique())
        a,b=st.columns(2)
        name=a.selectbox('Modèle à visualiser',avail,index=avail.index('ARIMA') if 'ARIMA' in avail else 0)
        p=b.selectbox('Fenêtre du test',['3 mois','6 mois','Tout'],index=0)
        q=f[(f.model==name)&f.Date.between(cfg['test_start'],cfg['test_end'])].set_index('Date').sort_index()
        q=range_slice(q,p)
        if len(q):
            row=q.iloc[-1]
            aa,bb,cc=st.columns(3)
            aa.metric('Dernier réel',ui.pct(row.actual,4))
            bb.metric('Dernière prévision',ui.pct(row.prediction,4))
            cc.metric('Erreur absolue moyenne',ui.pct((q.actual-q.prediction).abs().mean(),4))
            with st.container(border=True):
                st.subheader(f'{name} — rendement réel et prédit')
                ui.timeline(q,['actual','prediction'],['Réel','Prévu'],[ui.C['muted'],ui.C['mint']],title='Rendement',fmt='.1%',height=310,zero=True)
            with st.container(border=True):
                st.subheader('Résidus de prévision')
                r=q.assign(Erreur=q.actual-q.prediction)
                ui.bars(r,'Erreur','Réel − prévision',fmt='.1%',negative=True)
            ui.download(q.reset_index(),'Exporter prévisions datées','previsions.csv','model_predictions')
        else:st.info('Aucune prévision sur la période sélectionnée.')
    with trialtab:
        st.subheader('Configurations testées en validation')
        table(d3/'hyperparametres.csv','essais D03',percent=['RMSE','MAE'],height=270,key='grid_d03')
        table(d5/'hyperparametres.csv','essais D05',percent=['RMSE','MAE'],height=270,key='grid_d05')
        if (d3/'configuration.json').exists():
            with st.expander('Configuration économétrique retenue'):st.json(json.loads((d3/'configuration.json').read_text()),expanded=False)

    with st.expander('Extension V2 — Gradient Boosting et référence de risque',expanded=False):
        st.caption('Expérience historique complémentaire, distincte du protocole gelé B07-v1. Sélection sur validation uniquement.')
        table(ROOT/'reports/extensions_v2/benchmark_rendement.csv','benchmark complémentaire',key='v2mean')
        table(ROOT/'reports/extensions_v2/gradient_hyperparametres.csv','essais Gradient Boosting',key='v2gb')
        table(ROOT/'reports/extensions_v2/benchmark_risque.csv','benchmark risque complémentaire',key='v2risk')

elif view=='Risk Management':
    historical_context('models')
    d4=historical_models/'D04'
    allf=read(d4/'previsions_risque.csv',parse_dates=['Date'])
    if allf.empty:st.stop()
    f=allf.set_index('Date').loc['2025':cfg['test_end']]
    if f.empty:st.info('Aucune mesure de risque sur le test académique.');st.stop()
    period=st.selectbox('Période à visualiser',['3 mois','6 mois','Tout'],index=2)
    q=range_slice(f,period);v=q.iloc[-1]
    a,b,c,d=st.columns(4)
    a.metric('Volatilité prévue',ui.pct(v.volatility,3))
    b.metric('VaR 95 %',ui.pct(v.VaR95,3))
    c.metric('Expected Shortfall 95 %',ui.pct(v.ES95,3))
    n=int(q.breach95.sum())
    d.metric('Dépassements VaR 95 %',f'{n}/{len(q)}',f'{n/len(q):.2%} observé',delta_color='off')
    st.caption(f"Mesures journalières, dernière séance sélectionnée : {q.index.max():%d/%m/%Y}.")
    with st.expander('Convertir le risque en dollars', expanded=True):
        amount=st.number_input('Montant fictif exposé à TLT (USD)',min_value=0.0,value=10000.0,step=1000.0)
        m1,m2=st.columns(2);m1.metric('VaR 95 % estimée',ui.money(amount*v.VaR95));m2.metric('ES 95 % estimée',ui.money(amount*v.ES95))
        st.caption('Exemple sur la dernière prévision historique sélectionnée, pas un montant maximal garanti.')
    risk_col,loss_col=st.columns([1.1,1])
    with risk_col:
        with st.container(border=True):
            st.subheader('Risque prévu dans le temps')
            ui.timeline(q,['volatility','VaR95','ES95'],['Volatilité','VaR 95 %','ES 95 %'],[ui.C['blue'],ui.C['amber'],ui.C['red']],title='Risque journalier',fmt='.1%',height=300)
    with loss_col:
        with st.container(border=True):
            st.subheader('Pertes observées et seuil VaR')
            q=q.assign(Perte=-q.return_actual)
            ui.timeline(q,['Perte','VaR95'],['Perte réalisée','VaR 95 %'],[ui.C['muted'],ui.C['amber']],title='Perte quotidienne',fmt='.1%',height=300,zero=True,dashed='VaR 95 %')
    st.caption('Un dépassement survient lorsque la perte réalisée est supérieure à la VaR prévue.')
    verify=d4/'verification_academique.csv'
    if not verify.exists():verify=d4/'verification.csv'
    with st.expander('Vérification et diagnostics statistiques',expanded=True):
        table(verify,'vérification du risque',percent=['rate','mean_realized_tail_loss','mean_ES_on_breaches'],height=250,key='verifyrisk')
    with st.expander('Tests ARCH-LM, Ljung–Box et paramètres retenus'):
        table(d4/'diagnostics.csv','diagnostics',key='diagnosticrisk')
        table(d4/'parametres.csv','paramètres',key='paramsrisk')
    with st.expander('Essais ARCH / GARCH'):table(d4/'hyperparametres.csv','essais GARCH',key='gridrisk')
    ui.download(q.reset_index(),'Exporter mesures de risque','risque.csv','riskslice')
    ui.note('VaR : seuil de perte estimé sous le modèle. ES : perte moyenne conditionnelle au dépassement. Ces estimations ne garantissent pas une perte maximale.')

elif view=='Trading Strategy':
    s=st.selectbox('Stratégie simulée',['Direction','Filtre risque','Moyenne mobile'],index=1,
                  help='Direction : signal ARIMA. Filtre risque : même signal et dimensionnement GARCH. Moyenne mobile : comparaison au cours moyen sur 20 séances.')
    state=current_state();pending=state.get('pending')
    with st.container(border=True):
        upcoming_card(s,state)
    if pending and pending.get('execution_date')!=market_clock()['execution_date']:saved_signal(state,market_clock())
    with st.expander('Règles de décision et paramètres',expanded=False):
        ui.rule('Direction',f"Investissement si le rendement prévu dépasse le coût aller-retour ({ui.pct(cfg['round_trip_threshold'])}). Sinon, liquidités.")
        ui.rule('Filtre risque',f"Même seuil, exposition plafonnée par la volatilité cible quotidienne ({ui.pct(cfg['daily_vol_target'])}) et la VaR maximale ({ui.pct(cfg['max_var95'])}).")
        ui.rule('Moyenne mobile','Investissement si le prix ajusté à la clôture dépasse sa moyenne mobile de 20 séances.')
        st.caption('Signal après clôture, exécution simulée à l’ouverture suivante. Ni vente à découvert ni levier.')
        st.json(cfg,expanded=False)
    st.subheader('Historique des signaux')
    historical_context('backtest')
    journal=historical_output/'D06/journal.csv'
    h=read(journal,parse_dates=['Date'])
    if not h.empty:
        q=h[(h.strategy==s)&(h.cost_multiplier==1)].sort_values('Date')
        if not q.empty:
            counts=q.order.value_counts()
            a,b,c=st.columns(3);a.metric('Achats simulés',int(counts.get('BUY',0)));b.metric('Ventes simulées',int(counts.get('SELL',0)));c.metric('Maintiens',int(counts.get('HOLD',0)))
            with st.container(border=True):
                st.subheader('Exposition historique')
                ui.timeline(q.set_index('Date'),['target_weight'],['Exposition cible'],[ui.C['mint']],title='Fraction du capital',fmt='.0%',height=180,zero=True)
            display_cols=['Date','signal_date','mean_forecast','volatility','VaR95','target_weight','reason','order','quantity']
            ui.display(q[display_cols].tail(40).sort_values('Date',ascending=False),percent_cols=['mean_forecast','volatility','VaR95','target_weight'],
                renames={'Date':'Séance','signal_date':'Signal','mean_forecast':'Rendement prévu','target_weight':'Exposition cible','reason':'Motif','order':'Ordre','quantity':'Quantité'},height=280)
            ui.download(q,'Exporter les signaux historiques','signaux_historiques.csv','strategy_signals')

elif view=='Backtesting':
    historical_context('backtest')
    d6=historical_output/'D06'
    f=read(d6/'journal.csv',parse_dates=['Date']);scores=read(d6/'comparaison.csv')
    if f.empty or scores.empty:st.stop()
    a,b=st.columns([1,2])
    cost=a.radio('Coûts par côté',['0,10 %','0,20 %'],horizontal=True);m=1 if cost=='0,10 %' else 2
    choices=b.multiselect('Stratégies visibles',ui.STRATEGIES,default=ui.STRATEGIES)
    q=f[f.cost_multiplier==m];sc=scores[scores.cost_multiplier==m]
    def stat(s,c):return sc.loc[sc.strategy==s,c].iloc[0] if (sc.strategy==s).any() else float('nan')
    c1,c2,c3,c4=st.columns(4)
    c1.metric('Capital initial',ui.money(cfg['capital']))
    c2.metric('Direction',ui.money(stat('Direction','capital_final')),ui.pct(stat('Direction','net_return')))
    c3.metric('Filtre risque',ui.money(stat('Filtre risque','capital_final')),ui.pct(stat('Filtre risque','net_return')))
    c4.metric('Buy & Hold TLT',ui.money(stat('Buy & Hold','capital_final')),ui.pct(stat('Buy & Hold','net_return')))
    tab1,tab2,tab3=st.tabs(['Performance','Comparaison détaillée','Stabilité et transactions'])
    with tab1:
        if choices:
            names=[s for s in ui.STRATEGIES if s in choices]
            cols=[ui.STRAT_COLORS[ui.STRATEGIES.index(s)] for s in names]
            performance,ranking=st.columns([1.7,1])
            with performance:
                with st.container(border=True):
                    st.subheader('Évolution du capital net')
                    eq=q[q.strategy.isin(names)].pivot(index='Date',columns='strategy',values='equity')
                    ui.timeline(eq,[s for s in names if s in eq],colors=cols,title='USD',fmt=',.0f',height=310)
            with ranking:
                with st.container(border=True):
                    st.subheader('Rendement net')
                    chart=sc[sc.strategy.isin(names)].assign(**{'Rendement net (%)':lambda d:d.net_return*100})
                    ui.ranked(chart,'strategy','Rendement net (%)','%',fmt='.2f',height=310,good='max')
            with st.container(border=True):
                st.subheader('Drawdown depuis le plus haut')
                dd=q[q.strategy.isin(names)].pivot(index='Date',columns='strategy',values='drawdown')
                ui.timeline(dd,[s for s in names if s in dd],colors=cols,title='Drawdown',fmt='.0%',height=240,zero=True)
        else:st.info('Sélectionnez au moins une stratégie.')
    with tab2:
        fields=['strategy','capital_final','net_return','annual_return','annual_vol','sharpe','max_drawdown','trades','fees','slippage','mean_exposure','turnover']
        ui.display(sc[fields],percent_cols=['net_return','annual_return','annual_vol','max_drawdown','mean_exposure','turnover'],
            money_cols=['capital_final','fees','slippage'],renames={'strategy':'Stratégie','capital_final':'Capital final','net_return':'Rendement net','annual_return':'Rendement annuel','annual_vol':'Volatilité annuelle','max_drawdown':'Drawdown max.','trades':'Transactions','mean_exposure':'Exposition moyenne'},height=240)
        raw_export(d6/'comparaison.csv','Exporter toutes les métriques','backtest_scores')
        st.caption('Même capital initial et mêmes séances pour les cinq stratégies. Les coûts doublés modifient aussi le seuil de décision.')
    with tab3:
        st.subheader('Stabilité par année')
        table(d6/'stabilite.csv','stabilité',percent=['net_return','annual_vol'],key='stability')
        st.subheader('Journal des transactions')
        t=read(d6/'trades.csv')
        if not t.empty:
            if 'cost_multiplier' in t:t=t[t.cost_multiplier==m]
            ui.display(t.tail(100),height=300)
        raw_export(d6/'trades.csv','Exporter toutes les transactions','trades')
    ui.note('Les rendements passés ne préjugent pas des résultats futurs. Les références SPY sont disponibles dans les rapports D06.')

elif view=='Paper Trading':
    state=current_state();journal=state.get('journal',[])
    with st.container(border=True):
        upcoming_card('Filtre risque',state)
        if st.button('Générer / régler le signal prospectif',type='primary',width='content',
                     disabled=not mode.startswith('LIVE') or live_report is None):
            try:
                from src.paper import process
                from src.paper_daily import verify_snapshot,audit_state
                verify_snapshot(live_report.name); audit_state(state); process(live_report);st.rerun()
            except Exception as exc:st.warning(str(exc))
    pending=state.get('pending')
    if pending:saved_signal(state,market_clock(),compact=pending.get('execution_date')==market_clock()['execution_date'])
    st.subheader('Portefeuille virtuel')
    last_equity=journal[-1].get('equity') if journal else state['cash']
    a,b,c,d=st.columns(4)
    a.metric('Capital (dernière clôture)',ui.money(last_equity))
    b.metric('Liquidités (USD)',ui.money(state['cash']))
    c.metric('Parts TLT',f"{state['shares']:.6f}")
    d.metric('Séances prospectives réglées',f'{len(journal)} / 5')
    st.progress(min(len(journal)/5,1))
    st.caption('Objectif D08 : cinq séances prospectives effectivement observées. Aucun montant réel engagé.')
    a,b=st.columns(2);a.metric('Capital initial',ui.money(cfg['capital']));b.metric('Gain / perte virtuelle',ui.money(last_equity-cfg['capital']))
    with st.expander('Sauvegarde et audit du portefeuille'):
        st.caption('État persistant local. Conservez le dossier de preuves D08 et les snapshots; ne modifiez pas le JSON manuellement.')
        if PAPER_STATE.exists(): st.download_button('Exporter l’état JSON',PAPER_STATE.read_bytes(),'state.json','application/json',key='paper_state_export')
        try:
            from src.paper_daily import audit_state
            verified=audit_state(state);st.write(f"Séances vérifiées : {verified['verified_sessions']} / 5")
        except Exception as exc:st.warning(f'Audit indisponible : {exc}')
    tab1,tab2=st.tabs(['Journal prospectif','Replay historique'])
    with tab1:
        st.subheader('Séances réellement observées après le gel')
        if journal:
            jf=pd.DataFrame(journal)
            if 'equity' in jf and 'execution_date' in jf:
                with st.container(border=True):
                    st.subheader('Capital du portefeuille virtuel')
                    graph=jf.assign(Date=pd.to_datetime(jf.execution_date)).set_index('Date')
                    ui.timeline(graph,['equity'],['Capital net'],[ui.C['mint']],title='USD',height=230)
            ui.display(jf.sort_values('execution_date',ascending=False),percent_cols=['mean_forecast','volatility','VaR95','ES95','target_weight'],money_cols=['cash','equity'],height=280)
        else:st.info('Aucune séance prospective réglée. Le signal préparé est visible au-dessus, mais ne constitue pas encore une exécution.')
        raw_export(PAPER_STATE.parent/'journal.csv','Exporter le journal prospectif','paper_journal')
    with tab2:
        st.warning('Replay rétrospectif : ne compte pas comme preuve prospective. Données antérieures au gel.')
        path=historical_output/'D08/journal_replay.csv'
        if not path.exists():path=ROOT/'reports/D08/journal_replay.csv'
        if path.exists():
            replay=pd.read_csv(path,parse_dates=['Date']).sort_values('Date')
            a,b,c=st.columns(3)
            a.metric('Séances de replay',len(replay));b.metric('Capital final du replay',ui.money(replay.equity.iloc[-1]));c.metric('Transactions de replay',int((replay.order!='HOLD').sum()))
            ui.display(replay.sort_values('Date',ascending=False),percent_cols=['mean_forecast','volatility','VaR95','ES95','target_weight'],height=300)
            raw_export(path,'Exporter le journal replay','replay')
        else:st.info('Replay non disponible.')
