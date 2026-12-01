"""Daily theme counts for the shared COIN CSV.
Paragraph topics -> themes via 07_topic_labels.csv (outliers and noise topics have no theme).
n_theme_x = relevant articles that day with at least one paragraph in theme x (an article can count
for several themes, like a post tagged with a theme dictionary). 07_article_themes.csv also has the
main theme per article (most paragraphs; tie -> earliest paragraph) and paragraph counts per theme."""
import pandas as pd, numpy as np
KEY={'security & hacking':'security','existential risk':'risk','economy':'economy','China & geopolitics':'china',
     'regulation & law':'regulation','innovation & progress':'innovation','ethics & rights':'ethics'}
T=pd.read_csv('07_topic_labels.csv'); th=dict(zip(T.topic,T.theme))
main=pd.read_pickle('paras_topics.pkl')[['id','pi','topic']].assign(method='bertopic')
ipo=pd.read_pickle('ipo_paras_topics.pkl')[['id','pi','topic','method']]
P=pd.concat([main,ipo],ignore_index=True)
P.to_csv('07_paragraph_topics.csv',index=False)
P['theme']=P.topic.map(th).map(KEY)
A=pd.concat([pd.read_csv('../data/06_relevant_articles.csv',dtype=str),
             pd.read_csv('../data/ipo/06_relevant_articles.csv',dtype=str)])[['id','publish_date','nearest_event']]
def main_theme(g):
    g=g.dropna(subset=['theme'])
    if g.empty: return None
    c=g.theme.value_counts(); top=c[c==c.max()].index
    return g[g.theme.isin(top)].sort_values('pi').theme.iloc[0]
mt=P.groupby('id').apply(main_theme,include_groups=False).rename('main_theme')
cnt=P.dropna(subset=['theme']).pivot_table(index='id',columns='theme',values='pi',aggfunc='count',fill_value=0).add_prefix('paras_')
AT=A.merge(mt,left_on='id',right_index=True,how='left').merge(cnt,left_on='id',right_index=True,how='left')
AT['date']=AT.publish_date.str[:10]
AT.drop(columns='publish_date').to_csv('07_article_themes.csv',index=False)
D=pd.read_csv('../data/news_daily_counts.csv')
daily=pd.DataFrame({k:(AT[f'paras_{k}'].fillna(0)>0).groupby(AT.date).sum() for k in KEY.values() if f'paras_{k}' in AT})
for k in KEY.values():
    col=f'n_theme_{k}'
    vals=D.date.map(daily[k] if k in daily else pd.Series(dtype=int))
    D[col]=np.where(D.n_relevant.notna(), vals.fillna(0), np.nan)
D.to_csv('news_daily_counts.csv',index=False)
print('articles',len(AT),'with a main theme',AT.main_theme.notna().sum())
print(AT.main_theme.value_counts(dropna=False).to_dict())
tc=[c for c in D if c.startswith('n_theme')]
print(D[tc].sum().to_dict())
print('check: each theme <= n_relevant every day:', bool((D[tc].le(D.n_relevant,axis=0)|D[tc].isna()).all().all()))
