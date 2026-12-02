import numpy as np
import pandas as pd
import streamlit as st
from src import donnees as d
from src import graphiques as g

st.set_page_config(page_title='Profils énergétiques des départements',layout='wide')
def fr(x,n=1): return f'{x:,.{n}f}'.replace(',',' ').replace('.',',')
@st.cache_data
def charger(b): return d.lire_csv(b)
@st.cache_data
def preparer(x,c): return d.nettoyer(x,c)
@st.cache_data
def geo(): return d.charger_geojson()

def interpretation_trajectoire(tab,ref):
 seg=d.segment(ref); x=tab[tab.annee.map(d.segment)==seg]
 fin=x.annee.max(); piv=x.pivot(index='annee',columns='secteur',values='conso')
 if ref not in piv.index or fin==ref:return f'La série est limitée à la période comparable contenant {ref}.'
 e=((piv.loc[fin]/piv.loc[ref]-1)*100).dropna()
 return f'De {ref} à {fin}, l’évolution affichée va de {fr(e.min())} % ({e.idxmin()}) à {fr(e.max())} % ({e.idxmax()}); aucune comparaison ne franchit une rupture méthodologique.'
def interpretation_variations(tab):
 vals=[]
 for fil,gp in tab.groupby('filiere'):
  gp=gp.sort_values('annee'); p=gp.conso.pct_change()*100; ok=(gp.annee.diff()==1)&~gp.annee.isin([2015,2018])
  vals.extend([(abs(v),fil,int(a),v) for a,v in zip(gp.annee[ok],p[ok]) if pd.notna(v)])
 if not vals:return 'Aucune variation annuelle comparable ne peut être calculée avec ces filtres.'
 _,fil,a,v=max(vals); return f'La variation comparable la plus marquée est de {fr(v)} % pour {fil} en {a}.'
def interpretation_carte(dep,nom,val):
 if val is None:return f'{nom} est absent de la sélection territoriale affichée.'
 rang=int(dep.valeur.rank(ascending=False,method='min')[dep.code_dep.eq(code_sel)].iloc[0]); return f'{nom} se classe {rang}e sur {len(dep)} départements disposant d’une valeur exploitable.'
def interpretation_classement(dep,nom,val,n):
 if val is None:return f'{nom} ne dispose pas de valeur pour cette configuration.'
 med=dep.valeur.median(); return f'{nom} vaut {fr(val)} {unite}, contre une médiane de {fr(med)} {unite}; il reste affiché même hors du top {n}.'
def interpretation_specialisation(ecarts,nom):
 if ecarts is None or ecarts.empty:return f'Aucune comparaison sectorielle exploitable pour {nom}.'
 s=ecarts.abs().idxmax(); return f'Pour {nom}, l’écart descriptif le plus grand concerne {s} ({fr(ecarts[s])} points par rapport à la sélection nationale).'
def interpretation_hist(dep,val,nom):
 if val is None:return f'{nom} ne peut pas être positionné dans cette distribution.'
 return f'{nom} est au percentile {fr((dep.valeur<=val).mean()*100,0)} de la distribution affichée; cette position ne constitue pas un jugement de performance.'

fichiers=sorted(d.DOSSIER_DONNEES.glob('*.csv'))
if not fichiers: st.error('Placez le CSV dans data/.'); st.stop()
brut=charger(fichiers[0].read_bytes()); detect=d.detecter_colonnes(list(brut.columns)); col={}
with st.sidebar.expander('Correspondance des colonnes'):
 options=['(aucune)']+list(brut.columns)
 for cle,lab in d.LIBELLES.items():
  val=detect.get(cle); choix=st.selectbox(lab,options,index=options.index(val) if val in options else 0,key=cle); col[cle]=None if choix=='(aucune)' else choix
if any(not col[k] for k in d.OBLIGATOIRES): st.error('Colonnes obligatoires manquantes.'); st.stop()
df=preparer(brut,col); annees0=sorted(df.annee.unique())
st.sidebar.header('Filtres'); periode=st.sidebar.select_slider('Période',annees0,value=(2018 if 2018 in annees0 else annees0[0],annees0[-1])); base=df[df.annee.between(*periode)]
filieres=st.sidebar.multiselect('Filière',d.FILIERES,default=[x for x in d.FILIERES if x in set(base.filiere)])
secteurs_dispo=[x for x in d.SECTEURS if x in set(base.secteur)]; secteurs=st.sidebar.multiselect("Secteurs d'activité",secteurs_dispo,default=[x for x in secteurs_dispo if x!='Non affecté'])
dff=base[base.filiere.isin(filieres)&base.secteur.isin(secteurs)]
if dff.empty: st.warning('Aucune donnée avec ces filtres.'); st.stop()
annees=sorted(dff.annee.unique()); annee=st.sidebar.select_slider('Année analysée',annees,value=annees[-1]); ref=st.sidebar.selectbox('Année de référence',annees,index=annees.index(2019) if 2019 in annees else 0)
mesure=st.sidebar.radio('Indicateur territorial',['Consommation totale','Consommation moyenne par point de livraison']); par_site=mesure.endswith('livraison')
filiere_ind=None
if par_site:
 disponibles=[x for x in filieres if x in d.FILIERES]
 if not disponibles: st.warning('Sélectionnez une filière.'); st.stop()
 filiere_ind=st.sidebar.radio('Filière de la moyenne',disponibles,help="Les points de livraison de gaz et d’électricité ne sont pas additionnés : la moyenne est calculée séparément par filière.")
indicateur=mesure+(f' ({filiere_ind})' if par_site else ''); unite='MWh / point' if par_site else 'GWh'
dep=d.valeur_par_departement(dff,annee,par_site,filiere_ind)
if dep.empty: st.warning('Aucune valeur territoriale exploitable.'); st.stop()
noms=df[['code_dep','nom_dep']].drop_duplicates().sort_values('nom_dep'); nom_sel=st.sidebar.selectbox('Département à analyser',noms.nom_dep); code_sel=noms.loc[noms.nom_dep.eq(nom_sel),'code_dep'].iloc[0]
n_top=st.sidebar.slider('Taille du classement',5,20,10); val_s=dep.loc[dep.code_dep.eq(code_sel),'valeur']; val_sel=float(val_s.iloc[0]) if len(val_s) else None
k=st.sidebar.slider("Classes de l'histogramme",5,40,g.classes_fd(dep.valeur))

st.title('Profils énergétiques des départements')
st.caption('Priorité à la comparabilité statistique : moyennes par filière, ruptures non reliées, valeurs manquantes exclues explicitement.')
if periode[0]<2018: st.warning('Les années antérieures à 2018 comportent des ruptures de couverture ou de classement. Le graphique en indice est limité au segment contenant l’année de référence et les variations 2015/2018 ne sont pas calculées.')

temp_sec=dff.groupby(['annee','secteur'],as_index=False).conso.sum(); temp_fil=dff.groupby(['annee','filiere'],as_index=False).conso.sum(); secteur_txt=', '.join(secteurs)
l1,l2=st.columns(2)
with l1: st.plotly_chart(g.trajectoire(temp_sec,ref),width='stretch'); st.caption(interpretation_trajectoire(temp_sec,ref))
with l2: st.plotly_chart(g.variations(temp_fil),width='stretch'); st.caption(interpretation_variations(temp_fil))
l3,l4=st.columns(2)
with l3:
 st.plotly_chart(g.carte(dep,geo(),unite,indicateur,code_sel,annee,secteur_txt),width='stretch'); st.caption(interpretation_carte(dep,nom_sel,val_sel)); st.caption("Échelle plafonnée au 95e centile. Les valeurs supérieures restent exactes et signalées au survol; le contour rouge repère la sélection.")
with l4: st.plotly_chart(g.classement(dep,n_top,unite,indicateur,code_sel,annee,secteur_txt),width='stretch'); st.caption(interpretation_classement(dep,nom_sel,val_sel,n_top))
parts=d.parts_sectorielles(dff,annee); dp=d.parts_sectorielles(dff,annee,code_sel); ordre=[s for s in d.SECTEURS if s in parts.index]; ecarts=(dp.reindex(ordre).fillna(0)-parts.reindex(ordre)) if not dp.empty else None
l5,l6=st.columns(2)
with l5:
 if ecarts is not None: st.plotly_chart(g.specialisation(ecarts,annee,nom_sel),width='stretch')
 else: st.info('Département absent pour cette configuration.')
 st.caption(interpretation_specialisation(ecarts,nom_sel))
with l6: st.plotly_chart(g.histogramme(dep.valeur,val_sel,k,unite,annee,nom_sel,secteur_txt),width='stretch'); st.caption(interpretation_hist(dep,val_sel,nom_sel))

with st.expander('Contrôles de qualité appliqués'):
 st.markdown(f'''- **Valeurs manquantes :** exclues uniquement de l’indicateur concerné; {dep.valeur.isna().sum()} valeur non finie reste affichée.
- **Valeurs extrêmes :** conservées dans les calculs, le classement et les infobulles; seul le rendu colorimétrique de la carte est plafonné au 95e centile.
- **Départements absents :** message explicite, sans remplacement par zéro.
- **Unités :** `{unite}` pour la carte, le classement et l’histogramme; `%` ou points de pourcentage pour les graphiques relatifs.
- **Moyenne par point :** calculée pour une seule filière, consommation / nombre de points de livraison de cette même filière.''')
