import numpy as np
import plotly.graph_objects as go
COULEURS_SECTEUR={'Résidentiel':'#4C6A92','Tertiaire':'#3A9D9B','Industrie':'#7A7F3F','Agriculture':'#C2A878','Non affecté':'#A0A4A8'}
COULEURS_FILIERE={'Électricité':'#264653','Gaz':'#D9822B'}
SEL='#C44536'; NEUTRE='#B8C0C8'; TXT='#2F3640'; HAUTEUR=380

def _habiller(fig,titre,y=None,x=None):
 fig.update_layout(title=dict(text=titre,x=0,font=dict(size=15,color=TXT)),height=HAUTEUR,margin=dict(l=10,r=10,t=55,b=40),paper_bgcolor='white',plot_bgcolor='white',font=dict(color=TXT),legend=dict(orientation='h',y=-.22,x=0),hoverlabel=dict(namelength=-1))
 fig.update_xaxes(title=x,showgrid=False,linecolor='#C9CED3'); fig.update_yaxes(title=y,gridcolor='#ECEFF1',zeroline=False)
 return fig

def trajectoire(df,ref,secteur_label='Tous secteurs'):
 fig=go.Figure(); seg=0 if ref<2015 else (1 if ref<2018 else 2); limites=[(-9999,2014),(2015,2017),(2018,9999)][seg]
 data=df[df.annee.between(*limites)]
 for secteur,g in data.groupby('secteur'):
  g=g.sort_values('annee'); r=g.loc[g.annee==ref,'conso']
  if r.empty or r.iloc[0]<=0: continue
  y=g.conso/r.iloc[0]*100
  custom=np.column_stack([g['annee'], np.repeat(secteur,len(g))])
  fig.add_scatter(x=g.annee,y=y,mode='lines+markers',name=secteur,line=dict(color=COULEURS_SECTEUR.get(secteur,NEUTRE),width=2.5),customdata=custom,hovertemplate='Année : %{customdata[0]}<br>Secteur : %{customdata[1]}<br>Indice : %{y:.1f}<extra></extra>')
 fig.add_hline(y=100,line_dash='dot',line_color=TXT,annotation_text=f'base 100 = {ref}')
 fig.update_xaxes(dtick=1); return _habiller(fig,'Évolution par secteur, période méthodologiquement comparable',y='Indice (base 100)')

def variations(df):
 fig=go.Figure()
 for filiere,g in df.groupby('filiere'):
  g=g.sort_values('annee').copy(); g['pct']=g.conso.pct_change()*100
  g.loc[(g.annee.diff()!=1)|g.annee.isin([2015,2018]),'pct']=np.nan
  fig.add_bar(x=g.annee,y=g.pct,name=filiere,marker_color=COULEURS_FILIERE[filiere],customdata=np.repeat(filiere,len(g)),hovertemplate='Année : %{x}<br>Filière : %{customdata}<br>Variation : %{y:+.1f} %<extra></extra>')
 fig.add_hline(y=0,line_color=TXT); fig.update_layout(barmode='group'); fig.update_xaxes(dtick=1)
 return _habiller(fig,'Variation annuelle, sans calcul aux ruptures 2015 et 2018',y='Variation (%)')

def carte(df,geojson,unite,indicateur,code_sel,annee,secteur):
 if geojson is None:
  fig=go.Figure(); fig.add_annotation(text="Fond de carte indisponible : connexion requise au premier lancement.",showarrow=False)
  return _habiller(fig,'Carte indisponible')
 metro={'type':'FeatureCollection','features':[f for f in geojson['features'] if not f['properties']['code'].startswith('97')]}
 d=df[df.code_dep.isin({f['properties']['code'] for f in metro['features']})].copy(); cap=float(d.valeur.quantile(.95))
 custom=np.column_stack([d.nom_dep,np.repeat(annee,len(d)),np.repeat(secteur,len(d)),d.valeur,np.repeat(unite,len(d)),d.valeur>cap])
 fig=go.Figure(go.Choropleth(geojson=metro,locations=d.code_dep,z=d.valeur,featureidkey='properties.code',colorscale='Blues',zmin=float(d.valeur.min()),zmax=cap,customdata=custom,marker_line_color='white',marker_line_width=.5,colorbar=dict(title=unite),hovertemplate='Année : %{customdata[1]}<br>Département : %{customdata[0]}<br>Secteur : %{customdata[2]}<br>Valeur : %{customdata[3]:,.1f} %{customdata[4]}<br>Au-dessus du 95e centile : %{customdata[5]}<extra></extra>'))
 if code_sel in set(d.code_dep):
  s=d[d.code_dep==code_sel]; fig.add_trace(go.Choropleth(geojson=metro,locations=s.code_dep,z=[1],featureidkey='properties.code',colorscale=[[0,'rgba(0,0,0,0)'],[1,'rgba(0,0,0,0)']],showscale=False,marker_line_color=SEL,marker_line_width=3,hoverinfo='skip'))
 fig.update_geos(fitbounds='locations',visible=False); return _habiller(fig,f'{indicateur} par département')

def classement(df,n,unite,indicateur,code_sel,annee,secteur):
 top=df.nlargest(n,'valeur'); sel=df[df.code_dep==code_sel]; d=top
 if not sel.empty and code_sel not in set(top.code_dep): d=np.nan # marqueur interne
 if isinstance(d,float):
  import pandas as pd
  d=pd.concat([top,sel]).drop_duplicates('code_dep')
 d=d.sort_values('valeur'); colors=[SEL if c==code_sel else NEUTRE for c in d.code_dep]
 labels=[f'{v:,.1f}'.replace(',',' ') for v in d.valeur]
 custom=np.column_stack([np.repeat(annee,len(d)),d.nom_dep,np.repeat(secteur,len(d)),d.valeur,np.repeat(unite,len(d))])
 fig=go.Figure(go.Bar(x=d.valeur,y=d.nom_dep,orientation='h',marker_color=colors,text=labels,textposition='outside',cliponaxis=False,customdata=custom,hovertemplate='Année : %{customdata[0]}<br>Département : %{customdata[1]}<br>Secteur : %{customdata[2]}<br>Valeur : %{customdata[3]:,.1f} %{customdata[4]}<extra></extra>'))
 fig.update_xaxes(rangemode='tozero'); return _habiller(fig,f'Top {n} et département sélectionné ({indicateur.lower()})',x=unite)

def specialisation(ecarts,annee,departement):
 custom=np.column_stack([np.repeat(annee,len(ecarts)),np.repeat(departement,len(ecarts)),ecarts.index,ecarts.values])
 fig=go.Figure(go.Bar(x=ecarts.index,y=ecarts.values,marker_color=[COULEURS_SECTEUR.get(s,NEUTRE) for s in ecarts.index],customdata=custom,hovertemplate='Année : %{customdata[0]}<br>Département : %{customdata[1]}<br>Secteur : %{customdata[2]}<br>Écart : %{customdata[3]:+.1f} points<extra></extra>'))
 fig.add_hline(y=0,line_color=TXT); return _habiller(fig,'Spécialisation sectorielle',y='Écart (points de %)')

def histogramme(valeurs,val_sel,k,unite,annee,departement,secteur):
 v=np.asarray(valeurs.dropna(),float); edges=np.histogram_bin_edges(v,bins=k); counts,_=np.histogram(v,bins=edges); centres=(edges[:-1]+edges[1:])/2; widths=np.diff(edges)
 bornes=[f'[{a:.1f} ; {b:.1f}{"]" if i==len(counts)-1 else "["}' for i,(a,b) in enumerate(zip(edges[:-1],edges[1:]))]
 fig=go.Figure(go.Bar(x=centres,y=counts,width=widths,marker_color=NEUTRE,marker_line_color='white',customdata=np.column_stack([bornes]),hovertemplate='Classe : %{customdata[0]}<br>Départements : %{y}<extra></extra>'))
 if val_sel is not None:
  fig.add_vline(x=val_sel,line_color=SEL,line_width=3,annotation_text=f'{departement} : {val_sel:.1f} {unite}',annotation_font_color=SEL)
 fig.update_yaxes(rangemode='tozero'); return _habiller(fig,f'Distribution ({k} classes aux bornes explicites)',y='Nombre de départements',x=unite)

def classes_fd(valeurs):
 v=np.asarray(valeurs.dropna(),float)
 if len(v)<2:return 5
 q75,q25=np.percentile(v,[75,25]); h=2*(q75-q25)/(len(v)**(1/3))
 return 10 if h<=0 else int(np.clip(np.ceil((v.max()-v.min())/h),5,40))
