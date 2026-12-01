"""Assign new paragraphs (IPO window) to the existing 23 topics without refitting BERTopic.
# Run from pipeline/ after topics_first_run.py (needs its paras_topics.pkl). Usage: python assign_new_topics.py ../data/ipo/06_relevant_articles.csv
Same TF-IDF + SVD space as topics_first_run.py; a logistic regression trained
on the BERTopic labels of the original paragraphs (outliers = class -1) labels each new paragraph.
5-fold cross-validated agreement with BERTopic on the original paragraphs is printed."""
import pandas as pd, numpy as np, re, sys
from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize
P=pd.read_pickle('paras_topics.pkl')
boiler=re.compile(r'(transcript|copyright|all rights reserved|sign up|newsletter|subscribe|click here|follow us|this story|accuracy and availability)',re.I)
U=P.drop_duplicates('key').copy()
stops=list(ENGLISH_STOP_WORDS|{'said','says','say','ai','artificial','intelligence','new','like','just','also','would','could','one','year','years','people','according','told','time','week','percent','mr','ms','including','going','way','make','think','know','really','lot','don','it','s','thats','dont','im','weve','theyre','theres','yeah','thing','things','right','got','want','doesnt'})
tf=TfidfVectorizer(stop_words=stops,ngram_range=(1,2),min_df=5,max_df=0.5,sublinear_tf=True)
svd=TruncatedSVD(200,random_state=42)
E=normalize(svd.fit_transform(tf.fit_transform(U.para.tolist())))
lab=U.topic.values
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_predict
clf=LogisticRegression(max_iter=2000,C=5)
cv=cross_val_predict(clf,E,lab,cv=5); ok=lab!=-1
print(f"5-fold CV vs BERTopic: {100*(cv==lab).mean():.1f}% same label overall, {100*(cv[ok]==lab[ok]).mean():.1f}% on topic paragraphs")
clf.fit(E,lab)
# new paragraphs
A=pd.read_csv(sys.argv[1],dtype=str)
rows=[]
for i,t in zip(A.id,A.text.fillna('')):
    parts=[x.strip() for x in t.split('\n') if x.strip()]
    for pi,x in enumerate(parts):
        if len(x.split())>=25 and not boiler.search(x): rows.append((i,pi,x))
N=pd.DataFrame(rows,columns=['id','pi','para'])
En=normalize(svd.transform(tf.transform(N.para.tolist())))
N['topic']=clf.predict(En); N['prob']=clf.predict_proba(En).max(1).round(3)
N['method']='classifier'
print(f"new: {len(N)} paragraphs from {N.id.nunique()} articles; outliers {100*(N.topic==-1).mean():.1f}%")
N.to_pickle('ipo_paras_topics.pkl')
