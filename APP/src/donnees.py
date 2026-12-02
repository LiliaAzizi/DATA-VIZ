import io, json, re, unicodedata
from pathlib import Path
import numpy as np
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
DOSSIER_DONNEES = RACINE / 'data'
FICHIER_GEOJSON = DOSSIER_DONNEES / 'departements.geojson'
URL_GEOJSON = 'https://raw.githubusercontent.com/gregoiredavid/france-geojson/master/departements.geojson'
SECTEURS = ['Résidentiel','Tertiaire','Industrie','Agriculture','Non affecté']
FILIERES = ['Électricité','Gaz']
RUPTURES = [2015, 2018]
LIBELLES = {'annee':'Année','code_dep':'Code du département','nom_dep':'Nom du département (facultatif)','filiere':'Filière (électricité / gaz)','secteur':"Secteur d'activité",'conso':'Consommation (MWh)','sites':'Nombre de points de livraison (facultatif)'}
OBLIGATOIRES = ['annee','code_dep','filiere','secteur','conso']
REGLES = {
 'annee':[('annee',),('millesime',),('year',)], 'code_dep':[('code','departement'),('code','dept'),('code','dep')],
 'nom_dep':[('nom','departement'),('libelle','departement'),('nom','dep')], 'filiere':[('filiere',),('energie',)],
 'secteur':[('grand','secteur'),('secteur',)], 'conso':[('conso','totale','mwh'),('conso','total'),('consommation',),('conso',)],
 'sites':[('nb','sites'),('nombre','point'),('nombre','site'),('nb','point')]
}
EXCLUSIONS={'conso':('moy','max','min','ecart','median','corrigee')}

def normaliser(x):
 s=unicodedata.normalize('NFKD',str(x)).encode('ascii','ignore').decode().lower()
 return re.sub(r'[^a-z0-9]+','_',s).strip('_')

def detecter_colonnes(cols):
 norm={c:normaliser(c) for c in cols}; out={}; prises=set()
 for cle,regles in REGLES.items():
  out[cle]=None
  for mots in regles:
   cand=[c for c,n in norm.items() if c not in prises and all(m in n for m in mots) and not any(e in n for e in EXCLUSIONS.get(cle,()))]
   cand.sort(key=lambda c:('code' in norm[c], len(norm[c])))
   if cand: out[cle]=cand[0]; prises.add(cand[0]); break
 return out

def lire_csv(octets):
 for enc in ('utf-8-sig','latin-1'):
  for sep in (',',';','\t'):
   try: df=pd.read_csv(io.BytesIO(octets),sep=sep,encoding=enc,low_memory=False)
   except (UnicodeDecodeError,pd.errors.ParserError): continue
   if df.shape[1]>5: return df
 raise ValueError('Impossible de lire le CSV.')

def _secteur(x):
 s=normaliser(x)
 if s in ('r','res') or s.startswith('resid'): return 'Résidentiel'
 if s in ('t','ter') or s.startswith('tert'): return 'Tertiaire'
 if s in ('i','ind') or s.startswith('indus'): return 'Industrie'
 if s in ('a','agr') or s.startswith('agri'): return 'Agriculture'
 return 'Non affecté'

def _filiere(x):
 s=normaliser(x)
 if s.startswith('g'): return 'Gaz'
 if s.startswith('e'): return 'Électricité'
 return None

def _code_dep(x):
 s=re.sub(r'\.0$','',str(x).strip().upper())
 return s.zfill(2) if s.isdigit() and len(s)<=2 else s

def _nombre(s):
 if s.dtype==object: s=s.astype(str).str.replace(r'\s','',regex=True).str.replace(',','.',regex=False)
 return pd.to_numeric(s,errors='coerce')

def charger_geojson():
 if FICHIER_GEOJSON.exists(): return json.loads(FICHIER_GEOJSON.read_text(encoding='utf-8'))
 try:
  import urllib.request
  with urllib.request.urlopen(URL_GEOJSON, timeout=15) as r: contenu=r.read().decode('utf-8')
  FICHIER_GEOJSON.write_text(contenu,encoding='utf-8')
  return json.loads(contenu)
 except Exception:
  return None

def nettoyer(brut, colonnes):
 df=pd.DataFrame({'annee':pd.to_numeric(brut[colonnes['annee']],errors='coerce'),'code_dep':brut[colonnes['code_dep']].map(_code_dep),
  'filiere':brut[colonnes['filiere']].map(_filiere),'secteur':brut[colonnes['secteur']].map(_secteur),'conso':_nombre(brut[colonnes['conso']])})
 df['sites']=_nombre(brut[colonnes['sites']]) if colonnes.get('sites') else np.nan
 if colonnes.get('nom_dep'): df['nom_dep']=brut[colonnes['nom_dep']].astype(str)
 else: df['nom_dep']=df['code_dep']
 df=df.dropna(subset=['annee','code_dep','filiere','conso']); df=df[(df.conso>=0)&(df.sites.isna()|(df.sites>=0))]; df['annee']=df.annee.astype(int)
 return df.groupby(['annee','code_dep','nom_dep','filiere','secteur'],as_index=False).agg(conso=('conso','sum'),sites=('sites',lambda s:s.sum(min_count=1)))

def valeur_par_departement(df, annee, par_site=False, filiere_indicateur=None):
 x=df[df.annee==annee].copy()
 if par_site:
  if filiere_indicateur not in FILIERES: raise ValueError("Une seule filière doit être choisie pour une moyenne par point de livraison.")
  x=x[x.filiere==filiere_indicateur]
 d=x.groupby(['code_dep','nom_dep'],as_index=False).agg(conso=('conso','sum'),sites=('sites',lambda s:s.sum(min_count=1)))
 if par_site:
  d=d[d.sites>0].copy(); d['valeur']=d.conso/d.sites
 else: d['valeur']=d.conso/1000
 return d.replace([np.inf,-np.inf],np.nan).dropna(subset=['valeur'])

def parts_sectorielles(df,annee,code_dep=None):
 x=df[df.annee==annee]
 if code_dep is not None: x=x[x.code_dep==code_dep]
 s=x.groupby('secteur').conso.sum(); return s/s.sum()*100 if s.sum()>0 else s

def segment(annee):
 return 0 if annee<2015 else (1 if annee<2018 else 2)
