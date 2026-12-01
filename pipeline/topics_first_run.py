import pandas as pd, numpy as np, pickle, re
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer, ENGLISH_STOP_WORDS
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize
from umap import UMAP
from hdbscan import HDBSCAN
from bertopic import BERTopic
P=pd.read_pickle('paras.pkl')
boiler=re.compile(r'(transcript|copyright|all rights reserved|sign up|newsletter|subscribe|click here|follow us|this story|accuracy and availability)',re.I)
P=P[~P.para.str.contains(boiler)]
P['key']=P.para.str.lower().str.replace(r'\W+',' ',regex=True).str.strip()
U=P.drop_duplicates('key').copy(); print('paragraphs',len(P),'unique',len(U))
docs=U.para.tolist()
stops=list(ENGLISH_STOP_WORDS|{'said','says','say','ai','artificial','intelligence','new','like','just','also','would','could','one','year','years','people','according','told','time','week','percent','mr','ms','including','going','way','make','think','know','really','lot','don','it','s','thats','dont','im','weve','theyre','theres','yeah','thing','things','right','got','want','doesnt'})
tf=TfidfVectorizer(stop_words=stops,ngram_range=(1,2),min_df=5,max_df=0.5,sublinear_tf=True)
E=normalize(TruncatedSVD(200,random_state=42).fit_transform(tf.fit_transform(docs)))
um=UMAP(n_neighbors=15,n_components=5,min_dist=0.0,metric='cosine',random_state=42)
hd=HDBSCAN(min_cluster_size=50,min_samples=10,prediction_data=True)
cv=CountVectorizer(stop_words=stops,ngram_range=(1,2),min_df=5)
m=BERTopic(nr_topics=24,umap_model=um,hdbscan_model=hd,vectorizer_model=cv,verbose=False)
topics,_=m.fit_transform(docs,E); U['topic']=topics
P=P.merge(U[['key','topic']],on='key',how='left')
P.to_pickle('paras_topics.pkl')
info=m.get_topic_info(); rep=m.get_representative_docs()
rows=[]
for t in info.Topic:
    if t==-1: continue
    rows.append(dict(topic=t,unique_paras=int(info.loc[info.Topic==t,'Count'].item()),
      all_paras=int((P.topic==t).sum()),articles=int(P[P.topic==t].id.nunique()),
      words=', '.join(w for w,_ in m.get_topic(t)[:10]),
      ex1=rep[t][0][:300],ex2=rep[t][1][:300],ex3=rep[t][2][:300]))
T=pd.DataFrame(rows); T.to_csv('topic_info_raw.csv',index=False)
print('outliers', (U.topic==-1).sum(), 'of', len(U))
for r in rows: print(f"\n== {r['topic']} | {r['articles']} articles | {r['words']}\n  - {r['ex1'][:220]}\n  - {r['ex2'][:220]}")
