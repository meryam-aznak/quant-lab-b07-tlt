import fs from "node:fs/promises";
import path from "node:path";
import { Presentation, PresentationFile, FileBlob } from "@oai/artifact-tool";
const out=path.resolve('quant-lab-b07-tlt/reports/D10');
const p=Presentation.create({slideSize:{width:1280,height:720}});
const ink='#152C45', teal='#007B80', muted='#4E6578', bg='#F8FBFC', pale='#E7F1F2', white='#FFFFFF';
function text(s,name,str,x,y,w,h,size=20,color=ink,bold=false,align='left'){
 const a=s.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{style:'solid',fill:'none',width:0}});
 a.text=str;a.text.style={fontSize:size+'pt',fontFamily:'Arial',color,bold,alignment:align,verticalAlignment:'middle',wrap:'square',insets:0};return a;
}
function rect(s,x,y,w,h,fill){return s.shapes.add({geometry:'rect',position:{left:x,top:y,width:w,height:h},fill,line:{style:'solid',fill:'none',width:0}})}
function slide(title,sub,source,notes){
 const s=p.slides.add();s.background.fill=bg;
 rect(s,0,0,12,720,teal);text(s,'Title',title,64,42,1152,70,32,ink,true);
 if(sub)text(s,'Subtitle',sub,64,118,1152,55,17,muted);
 rect(s,64,660,1152,1,'#C9D8DE');text(s,'Source',source,64,664,1090,36,10,muted);
 text(s,'Page',String(p.slides.items.length).padStart(2,'0'),1170,664,46,36,10,muted,false,'right');
 s.speakerNotes.text=[...notes,'Source : '+source];return s;
}
function call(s,label,value,desc,x,y,w){
 text(s,'Panel heading',label,x,y,w,36,18,muted,true);
 text(s,'Value',value,x,y+45,w,92,43,teal,true);
 text(s,'Explanation',desc,x,y+147,w,125,19,ink);
}
function block(s,title,body,x,y,w,h=190){
 text(s,'Panel heading',title,x,y,w,42,22,teal,true);text(s,'Body',body,x,y+52,w,h-52,19,ink);
}
function table(s,rows,x,y,w,h,widths){
 const t=s.tables.add({rows:rows.length,columns:rows[0].length,left:x,top:y,width:w,height:h,values:rows,columnWidths:widths});
 for(let i=0;i<rows.length;i++){t.rows[i].height=h/rows.length;for(let j=0;j<rows[0].length;j++){let c=t.getCell(i,j);c.fill=i===0?ink:i%2?pale:white;c.text.style={fontFamily:'Arial',fontSize:'17pt',color:i===0?white:ink,bold:i===0};}}
 return t;
}
function chart(s,cat,series,x,y,w,h,axisFormat='0.00'){
 return s.charts.add('bar',{position:{left:x,top:y,width:w,height:h},categories:cat,series,
 hasLegend:series.length>1,legend:{position:'bottom',textStyle:{fontFamily:'Arial',fontSize:'14pt'}},
 xAxis:{textStyle:{fontFamily:'Arial',fontSize:'14pt'}},yAxis:{numberFormatCode:axisFormat,textStyle:{fontFamily:'Arial',fontSize:'12pt'},majorGridlines:{style:'solid',fill:'#D7E3E8',width:1}},
 dataLabels:{showValue:true,position:'outEnd',numberFormatCode:axisFormat,textStyle:{fontSize:'12pt',fontFamily:'Arial'}}});
}
{
 const s=p.slides.add();s.background.fill=ink;rect(s,0,0,17,720,teal);
 text(s,'Cover kicker','TRADING INTELLIGENT  /  PROJET INTÉGRATEUR',70,58,1135,45,18,'#91D1D1',true);
 text(s,'Title','QUANT LAB B07\nPrévision, risque et décision sur TLT',70,149,1110,210,45,white,true);
 text(s,'Subtitle','Une meilleure prévision statistique donne-t-elle un meilleur trading ?',70,383,1060,84,24,'#D6E8E9');
 rect(s,70,500,1100,1,'#709196');
 text(s,'Authors','Meryam Aznak et Nouhaila Elbouhali\nEncadrant : Pr. Tawfik Masrour',70,522,700,85,19,white);
 text(s,'Date','Université Mohammed V de Rabat\nDécembre 2026',805,522,365,85,17,'#D6E8E9',false,'right');
 s.speakerNotes.text=['Poser la question B07 : la précision statistique ne garantit pas un rendement net.','Présenter le cadre pédagogique et l’équipe. Source : cahier commun B07, README du projet.'];
}
{
 const s=slide('La qualité prédictive ne suffit pas','Étude rétrospective, 459 séances académiques de test','Source : D03, D04, D06 — résultats calculés sur snapshot du 26/12/2026',['Deux ordres ARIMA seulement : interpréter le rendement avec prudence.','Le filtre réduit l’exposition et la volatilité mais pas le risque de modèle.']);
 call(s,'Prévision','0,6949 %','RMSE test ARIMA, contre 0,6953 % pour le naïf.',64,215,370);
 call(s,'Trading directionnel','+1,58 %','Rendement net, deux ordres, capital final 101 578 USD.',450,215,370);
 call(s,'Risque filtré','+0,87 %','Capital final 100 872 USD, volatilité annualisée 0,49 %.',836,215,370);
 rect(s,64,535,1152,90,pale);text(s,'Conclusion','À coûts doublés, les deux stratégies restent en liquidités. Aucune preuve de rentabilité robuste.',83,548,1100,65,19,ink,true);
}
{
 const s=slide('Protocole temporel et données','TLT et SPY, OHLCV journaliers, source déclarée Yahoo Finance','Source : snapshot 20261226T200300Z-26b27ad1 et cahier commun',['La cible est le rendement simple clôture-à-clôture. Les observations du jour d’exécution n’entrent pas dans le signal.','Le test est hors apprentissage mais demeure rétrospectif au regard du gel de stratégie.']);
 const arr=[['2018–2022','Apprentissage'],['2023–2024','Validation'],['2025–30/10/26','Test académique'],['02/11–24/12/26','Replay']];
 for(let i=0;i<4;i++){let x=64+i*288;rect(s,x,224,268,135,i===2?teal:pale);text(s,'Période',arr[i][0],x+10,236,248,50,20,i===2?white:ink,true,'center');text(s,'Rôle',arr[i][1],x+10,295,248,48,17,i===2?white:ink,false,'center');}
 block(s,'2 258 séances communes','Audit des dates, doublons, prix, volumes, synchronisation et calendrier NYSE.',64,408,530,180);
 block(s,'Gel du 27 décembre 2026','Test et replay rétrospectifs. Le suivi prospectif commence après le gel.',663,408,550,180);
}
{
 const s=slide('Une chaîne de décision reproductible','De la donnée de marché à un portefeuille fictif','Source : modules Python du dépôt, D01–D09',['Démontrer que les calculs sont dans les modules, pas seulement dans les notebooks.','La décision exploite la prévision et le risque avant d’appliquer les coûts.']);
 const boxes=[['Données','TLT / SPY'],['Variables','Retards, moyennes'],['Modèles','ARIMA / ML / MLP'],['Risque','GARCH / VaR / ES'],['Décision','Long ou cash']];
 for(let i=0;i<5;i++){const x=64+i*230;rect(s,x,233,210,158,i%2?white:pale);text(s,'Etape',boxes[i][0],x+12,245,186,45,20,teal,true,'center');text(s,'Détail',boxes[i][1],x+12,295,186,75,16,ink,false,'center');if(i<4)text(s,'Flèche','→',x+211,280,19,45,14,teal,true,'center')}
 rect(s,64,456,548,117,ink);rect(s,668,456,548,117,teal);
 text(s,'Backtest','Backtesting historique\nCapital, frais, drawdown',78,466,520,95,21,white,true,'center');
 text(s,'Paper','Paper Trading\nSignal et journal prospectif',682,466,520,95,21,white,true,'center');
}
{
 const s=slide('SARIMAX domine la validation','Le gain de RMSE ne se maintient pas sur le test académique','Source : reports/final/D03/comparaison_validation.csv et comparaison_test.csv',['19 configurations ARIMA/SARIMA/SARIMAX testées.','ARIMA (1,0,1), SARIMA (1,0,1)(0,0,1,5), SARIMAX (1,0,1) avec SPY retardé. Saison non démontrée.']);
 table(s,[['Modèle','RMSE validation (%)','RMSE test (%)'],['Naïf','1,0338','0,6953'],['ARIMA','1,0315','0,6949'],['SARIMA','1,0379','0,6979'],['SARIMAX','1,0282','0,7031']],64,208,730,340,[215,255,260]);
 block(s,'Diagnostics','ADF rejette la racine unitaire sur les rendements. Ljung-Box détecte encore de la dépendance dans les résidus.',834,207,374,240);
 text(s,'Implication','Saisonnalité non retenue dans le meilleur SARIMAX.',834,462,374,120,19,teal,true);
}
{
 const s=slide('ML et Deep Learning : gains limités','Configurations sélectionnées uniquement sur 2023–2024','Source : reports/final/D05/comparaison_academique.csv, configuration.json',['24 variables retardées; scaler ajusté sur train seulement.','Ridge alpha 1000, forêt 200 arbres profondeur 3, MLP 8/8 neurones 20 époques.']);
 table(s,[['Modèle','RMSE validation (%)','RMSE test (%)','Direction test (%)'],['Ridge','1,0354','0,7049','48,58'],['Random Forest','1,0296','0,6970','49,67'],['MLP PyTorch','1,0364','0,7016','52,29'],['ARIMA','1,0315','0,6949','51,42']],64,209,1152,340,[294,294,278,286]);
 text(s,'Takeaway','Le MLP prévoit le signe légèrement plus souvent, mais ARIMA reste meilleur en RMSE sur le test.',64,567,1152,65,20,teal,true);
}
{
 const s=slide('GARCH réduit l’erreur de variance','GARCH(1,1) retenu sur QLIKE de validation, parmi six candidats','Source : reports/final/D04/verification_academique.csv et parametres.csv',['ARCH-LM sur résidus ARIMA : p très faible. Après standardisation GARCH, p ≈ 0,976 sur historique train+validation.','VaR/ES supposent la normalité conditionnelle, limite en cas de queues épaisses.']);
 call(s,'Persistance','0,9813','α=0,0922 ; β=0,8891. Chocs de volatilité persistants.',64,212,370);
 call(s,'VaR 95 %','17 / 459','3,70 % de violations, contre 5 % attendu.',450,212,370);
 call(s,'Variance MSE','−31,5 %','6,84 × 10⁻⁹ contre 9,99 × 10⁻⁹ pour une variance constante.',836,212,370);
 rect(s,64,535,1152,86,pale);text(s,'Caveat','La filtration du risque vise à contrôler la fraction investie, pas à garantir une protection contre toute perte.',82,545,1113,65,19,ink,true);
}
{
 const s=slide('Deux stratégies, une même prévision','Long/cash, capital initial 100 000 USD fictifs, aucun levier','Source : configs/strategy.json, src/strategy.py, src/backtest.py',['Le seuil vaut 0,20 % aller-retour aux coûts normaux. Les coûts effectifs sont déduits par côté.','Le dimensionnement utilise une cible de volatilité quotidienne 0,8 % et une VaR95 maximale 1,8 %.']);
 block(s,'Direction','Si μ > 0,20 %, w = 100 %. Sinon w = 0 % (cash).',64,206,540,230);
 block(s,'Filtre risque','Même seuil, puis w = min(1, 0,008/σ, 0,018/VaR95). Une volatilité élevée réduit la position.',670,206,546,230);
 rect(s,64,475,1152,116,pale);text(s,'Timeline','Clôture t : signal et motif\nOuverture t+1 : ordre, glissement de 0,05 %, commission de 0,05 %',82,485,1116,98,21,ink,true);
}
{
 const s=slide('Résultat net : deux ordres ARIMA','Test du 02/01/2025 au 30/10/2026, coûts 0,10 % par côté','Source : reports/D06/comparaison.csv, benchmark_spy_stats.csv',['Le capital TLT buy-and-hold termine à 100 656 USD. SPY est un autre actif et son gain net est 30,61 %.','Comparer les ordres, pas uniquement le capital. La volatilité du filtre est plus faible, avec gain réduit.']);
 table(s,[['Stratégie','Capital final (USD)','Rendement net','Vol. annualisée','Ordres'],['Direction','101 578','+1,58 %','0,88 %','2'],['Filtre risque','100 872','+0,87 %','0,49 %','2'],['Buy & Hold TLT','100 656','+0,66 %','11,05 %','1'],['Cash','100 000','0,00 %','0,00 %','0'],['Moyenne mobile','81 719','−18,28 %','7,61 %','73']],64,200,1152,364,[260,230,222,240,200]);
 text(s,'Takeaway','À coûts doublés, direction et filtre : 0 transaction, 100 000 USD. Le gain disparaît.',64,580,1152,50,19,teal,true);
}
{
 const s=slide('La précision ne garantit pas le rendement','Même règle directionnelle, mêmes dates, coûts normaux','Source : reports/D06/comparaison_modeles_trading.csv',['SARIMAX meilleur en validation, mais pertes nettes au test.','Ce classement économique n’est pas utilisé pour réoptimiser la stratégie.']);
 table(s,[['Modèle','RMSE test (%)','Rendement net direction','Rendement net filtré'],['ARIMA','0,6949','+1,58 %','+0,87 %'],['Random Forest','0,6970','+0,23 %','−0,05 %'],['MLP','0,7016','−0,31 %','−0,38 %'],['SARIMAX','0,7031','−4,54 %','−3,12 %'],['Ridge','0,7049','−3,83 %','−2,69 %']],64,206,1152,364,[240,250,330,332]);
 text(s,'Takeaway','Le seuil d’achat, le turnover, l’exposition et les coûts expliquent le découplage.',64,580,1152,48,19,teal,true);
}
{
 const s=slide('Démonstration et suivi prospectif','Six vues Streamlit, mode DEMO reproductible et actualisation LIVE','Source : app.py, reports/D08, reports/D09/pytest_results.txt',['Montrer l’application puis le replay. Préciser que les séances historiques ne sont pas une preuve après gel.','Présenter le signal réel préparé pour le 28/12, et le journal qui se remplira avec les séances nouvelles.']);
 block(s,'Application DEMO','Market Data, Model Laboratory, Risk Management, Trading Strategy, Backtesting, Paper Trading.',64,204,540,190);
 block(s,'Paper trading','38 séances replay : 38 HOLD. Premier signal prospectif en attente pour le 28/12/2026.',670,204,546,190);
 block(s,'Vérification','37 tests passés ; six vues DEMO parcourues. Installation et recalcul documentés.',64,425,540,190);
 block(s,'À terminer après gel','Cinq séances réellement observées et journalisées. Publication GitHub et démonstration par le binôme.',670,425,546,190);
}
{
 const s=slide('Conclusion','Prévoir, décider et vérifier : trois problèmes différents','Source : synthèse des résultats D03–D09',['Rappeler que la faible fréquence de décisions empêche une conclusion robuste.','La cible future pourrait mieux correspondre à l’intervalle de détention.']);
 text(s,'Conclusion principale','Un bon RMSE n’implique pas un meilleur trading.',64,214,1120,120,35,teal,true);
 block(s,'Notre constat','Le filtre réduit l’exposition et la volatilité, mais réduit aussi le rendement sur ce test.',64,380,542,210);
 block(s,'Prochaine preuve','Observer de nouvelles séances après le gel, conserver chaque signal daté et ne pas ajuster la règle rétroactivement.',670,380,546,210);
}
await fs.mkdir('slide-build/render',{recursive:true});
const pptx=await PresentationFile.exportPptx(p);const filename=path.join(out,'Presentation_soutenance_B07.pptx');await pptx.save(filename);
for(let i=0;i<p.slides.items.length;i++){
 let png=await p.export({slide:p.slides.items[i],format:'png',scale:1});
 await fs.writeFile('slide-build/render/slide-'+String(i+1).padStart(2,'0')+'.png',new Uint8Array(await png.arrayBuffer()));
}
const reopened=await PresentationFile.importPptx(await FileBlob.load(filename));console.log('reopened slide count:',reopened.slides.items.length);
