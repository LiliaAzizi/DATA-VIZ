import pandas as pd
from src import donnees as d

def mini():
 return pd.DataFrame({'annee':[2025]*4,'code_dep':['01']*4,'nom_dep':['A']*4,'filiere':['Gaz','Gaz','Électricité','Électricité'],'secteur':['Résidentiel','Industrie']*2,'conso':[100,200,300,400],'sites':[10,20,30,40]})
def test_moyenne_filiere_non_additive():
 x=mini(); gaz=d.valeur_par_departement(x,2025,True,'Gaz').valeur.iloc[0]; elec=d.valeur_par_departement(x,2025,True,'Électricité').valeur.iloc[0]
 assert gaz==10 and elec==10

def test_moyenne_mixte_refusee():
 import pytest
 with pytest.raises(ValueError): d.valeur_par_departement(mini(),2025,True,None)

def test_total_combine(): assert d.valeur_par_departement(mini(),2025,False).valeur.iloc[0]==1.0

def test_segments(): assert d.segment(2014)!=d.segment(2015) and d.segment(2017)!=d.segment(2018)
