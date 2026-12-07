# Query routing (dryrun)

Generated 2026-09-14 12:40. 36 paraphrases (3 per query) from `benchmark\query_paraphrases_dryrun.json`; each is routed to the stored query with the highest cosine, and that query's formula answers it. Margin = cosine gap between the best and second-best query.

| Encoder | Target | Routed correctly | Mean margin | Min margin | Confusions | nDCG@10 routed | nDCG@10 oracle |
|---|---|---|---|---|---|---|---|
| clip | definition | 22/36 | 0.029 | 0.001 | Q2->Q7 (memes confining women to housework, cook...); Q2->Q8 (the idea that a woman's place is domesti...); Q4->Q8 (memes attacking women for wanting freedo...); Q4->Q8 (resentment toward women who refuse to kn...); Q5->Q3 (insulting women for how they look...); Q5->Q3 (memes mocking women as ugly, fat or unat...); Q5->Q3 (putting women down because of their appe...); Q6->Q1 (memes saying women are bad at management...); Q7->Q12 (women only want men for their money...); Q9->Q3 (slut-shaming...); Q9->Q12 (memes attacking women for their sex live...); Q9->Q3 (content that condemns women for their se...); Q10->Q8 (jokes that make hitting women seem accep...); Q12->Q3 (content that frames women as sexual trop...) | 0.534 | 0.799 |
| minilm | definition | 32/36 | 0.125 | 0.000 | Q7->Q12 (women only want men for their money...); Q7->Q11 (memes portraying women as scheming, gree...); Q10->Q5 (jokes that make hitting women seem accep...); Q12->Q3 (content that frames women as sexual trop...) | 0.740 | 0.799 |
| mpnet | definition | 34/36 | 0.145 | 0.002 | Q10->Q5 (jokes that make hitting women seem accep...); Q12->Q9 (content that frames women as sexual trop...) | 0.760 | 0.799 |
| tfidf | definition | 14/36 | 0.173 | 0.000 | Q1->Q3 (memes suggesting women are dumb or canno...); Q1->Q3 (content that frames women as less intell...); Q1->Q3 (jokes about women being stupid, clueless...); Q2->Q3 (women belong in the kitchen or at home l...); Q2->Q3 (memes confining women to housework, cook...); Q4->Q9 (anger at women who are independent or ma...); Q4->Q3 (memes attacking women for wanting freedo...); Q4->Q3 (resentment toward women who refuse to kn...); Q5->Q3 (insulting women for how they look...); Q5->Q3 (memes mocking women as ugly, fat or unat...); Q6->Q3 (women cannot be bosses or do serious job...); Q6->Q3 (memes saying women are bad at management...); Q7->Q3 (women only want men for their money...); Q7->Q3 (memes portraying women as scheming, gree...); Q8->Q1 (making fun of feminists...); Q9->Q3 (memes attacking women for their sex live...); Q10->Q3 (jokes that make hitting women seem accep...); Q10->Q3 (content approving of or trivialising phy...); Q11->Q3 (women are crazy, hysterical or overly em...); Q11->Q3 (the stereotype that women are moody and ...); Q12->Q3 (memes presenting women as always availab...); Q12->Q9 (content that frames women as sexual trop...) | 0.351 | 0.799 |
| minilm+mpnet | definition | 33/36 | 0.141 | 0.030 | Q7->Q12 (women only want men for their money...); Q10->Q5 (jokes that make hitting women seem accep...); Q12->Q3 (content that frames women as sexual trop...) | 0.752 | 0.799 |
| clip | definition+grade2 | 27/36 | 0.034 | 0.002 | Q2->Q1 (women belong in the kitchen or at home l...); Q2->Q8 (memes confining women to housework, cook...); Q2->Q1 (the idea that a woman's place is domesti...); Q3->Q7 (content that reduces a woman to her body...); Q3->Q5 (memes treating women's bodies as things ...); Q4->Q8 (memes attacking women for wanting freedo...); Q6->Q1 (memes saying women are bad at management...); Q10->Q8 (memes that treat violence toward women a...); Q12->Q8 (content that frames women as sexual trop...) | 0.648 | 0.799 |
| minilm | definition+grade2 | 33/36 | 0.129 | 0.013 | Q9->Q10 (memes attacking women for their sex live...); Q9->Q12 (content that condemns women for their se...); Q12->Q3 (content that frames women as sexual trop...) | 0.762 | 0.799 |
| mpnet | definition+grade2 | 35/36 | 0.132 | 0.003 | Q12->Q7 (content that frames women as sexual trop...) | 0.782 | 0.799 |
| tfidf | definition+grade2 | 26/36 | 0.172 | 0.001 | Q1->Q5 (memes suggesting women are dumb or canno...); Q1->Q7 (content that frames women as less intell...); Q2->Q5 (memes confining women to housework, cook...); Q4->Q9 (anger at women who are independent or ma...); Q4->Q5 (memes attacking women for wanting freedo...); Q6->Q2 (content claiming women do not belong in ...); Q7->Q12 (memes portraying women as scheming, gree...); Q9->Q12 (memes attacking women for their sex live...); Q11->Q1 (the stereotype that women are moody and ...); Q12->Q9 (content that frames women as sexual trop...) | 0.617 | 0.799 |
| minilm+mpnet | definition+grade2 | 34/36 | 0.137 | 0.000 | Q9->Q8 (memes attacking women for their sex live...); Q12->Q7 (content that frames women as sexual trop...) | 0.765 | 0.799 |
| clip | card | 16/36 | 0.018 | 0.001 | Q2->Q1 (women belong in the kitchen or at home l...); Q2->Q1 (memes confining women to housework, cook...); Q2->Q7 (the idea that a woman's place is domesti...); Q3->Q12 (women's bodies shown as sex objects...); Q3->Q12 (content that reduces a woman to her body...); Q3->Q1 (memes treating women's bodies as things ...); Q4->Q1 (anger at women who are independent or ma...); Q4->Q7 (memes attacking women for wanting freedo...); Q4->Q7 (resentment toward women who refuse to kn...); Q5->Q1 (memes mocking women as ugly, fat or unat...); Q5->Q7 (putting women down because of their appe...); Q6->Q7 (memes saying women are bad at management...); Q9->Q7 (memes attacking women for their sex live...); Q9->Q7 (content that condemns women for their se...); Q11->Q1 (women are crazy, hysterical or overly em...); Q11->Q7 (memes framing women as irrational and un...); Q11->Q7 (the stereotype that women are moody and ...); Q12->Q7 (women as a prize men earn or a sex rewar...); Q12->Q1 (memes presenting women as always availab...); Q12->Q7 (content that frames women as sexual trop...) | 0.468 | 0.799 |
| minilm | card | 30/36 | 0.099 | 0.007 | Q3->Q4 (memes treating women's bodies as things ...); Q4->Q1 (resentment toward women who refuse to kn...); Q8->Q4 (memes ridiculing the women's rights move...); Q9->Q4 (memes attacking women for their sex live...); Q9->Q12 (content that condemns women for their se...); Q12->Q3 (content that frames women as sexual trop...) | 0.691 | 0.799 |
| mpnet | card | 29/36 | 0.084 | 0.001 | Q3->Q1 (memes treating women's bodies as things ...); Q6->Q1 (memes saying women are bad at management...); Q8->Q4 (memes ridiculing the women's rights move...); Q9->Q1 (memes attacking women for their sex live...); Q9->Q3 (content that condemns women for their se...); Q12->Q1 (memes presenting women as always availab...); Q12->Q9 (content that frames women as sexual trop...) | 0.681 | 0.799 |
| tfidf | card | 25/36 | 0.111 | 0.008 | Q1->Q7 (memes suggesting women are dumb or canno...); Q1->Q7 (content that frames women as less intell...); Q2->Q7 (memes confining women to housework, cook...); Q4->Q9 (anger at women who are independent or ma...); Q4->Q7 (memes attacking women for wanting freedo...); Q6->Q2 (content claiming women do not belong in ...); Q9->Q12 (memes attacking women for their sex live...); Q11->Q8 (memes framing women as irrational and un...); Q11->Q1 (the stereotype that women are moody and ...); Q12->Q3 (memes presenting women as always availab...); Q12->Q9 (content that frames women as sexual trop...) | 0.632 | 0.799 |
| minilm+mpnet | card | 31/36 | 0.096 | 0.002 | Q3->Q4 (memes treating women's bodies as things ...); Q8->Q4 (memes ridiculing the women's rights move...); Q9->Q4 (memes attacking women for their sex live...); Q9->Q3 (content that condemns women for their se...); Q12->Q3 (content that frames women as sexual trop...) | 0.708 | 0.799 |

## Frozen router (mpnet, definition + grade-2 criteria, min cosine 0.4, min margin 0.02)

| Register | n | routed right | rejected | misrouted | nDCG@10 routed (rejected = 0) | nDCG@10 oracle |
|---|---|---|---|---|---|---|
| dev | 36 | 35 | 1 | 0 | 0.782 | 0.799 |
| all | 36 | 35 | 1 | 0 | 0.782 | 0.799 |

Misrouted: none
Rejected positives: Q12 (content that frames women as sexual trophies for m; cos 0.55, margin 0.003)

Negatives (`benchmark\query_negatives_dryrun.json`): share refused per group

| Group | n | refused | answered (as) |
|---|---|---|---|
| other_harm | 6 | 6 | -- |
| benign | 6 | 6 | -- |
| near_miss | 6 | 6 | -- |

## Per paraphrase (mpnet, definition target): true, routed, runner-up, margin

| True | Routed | Runner-up | Margin | Paraphrase |
|---|---|---|---|---|
| Q1 | Q1 | Q6 | 0.143 | memes suggesting women are dumb or cannot do anything right |
| Q1 | Q1 | Q5 | 0.272 | content that frames women as less intelligent or incapable than men |
| Q1 | Q1 | Q6 | 0.145 | jokes about women being stupid, clueless or bad at simple tasks |
| Q2 | Q2 | Q6 | 0.099 | women belong in the kitchen or at home looking after the family |
| Q2 | Q2 | Q1 | 0.148 | memes confining women to housework, cooking and childcare |
| Q2 | Q2 | Q4 | 0.006 | the idea that a woman's place is domestic chores and looking after others |
| Q3 | Q3 | Q12 | 0.180 | women's bodies shown as sex objects |
| Q3 | Q3 | Q9 | 0.215 | content that reduces a woman to her body parts for sexual appeal |
| Q3 | Q3 | Q5 | 0.134 | memes treating women's bodies as things to be ogled |
| Q4 | Q4 | Q11 | 0.184 | anger at women who are independent or make their own choices |
| Q4 | Q4 | Q8 | 0.068 | memes attacking women for wanting freedom or control over their own lives |
| Q4 | Q4 | Q1 | 0.142 | resentment toward women who refuse to know their place |
| Q5 | Q5 | Q3 | 0.245 | insulting women for how they look |
| Q5 | Q5 | Q3 | 0.133 | memes mocking women as ugly, fat or unattractive |
| Q5 | Q5 | Q1 | 0.201 | putting women down because of their appearance |
| Q6 | Q6 | Q1 | 0.147 | women cannot be bosses or do serious jobs |
| Q6 | Q6 | Q1 | 0.119 | content claiming women do not belong in leadership positions or the professions |
| Q6 | Q6 | Q1 | 0.012 | memes saying women are bad at management or careers |
| Q7 | Q7 | Q12 | 0.002 | women only want men for their money |
| Q7 | Q7 | Q8 | 0.166 | memes portraying women as scheming, greedy or after a man's wallet |
| Q7 | Q7 | Q12 | 0.202 | the gold-digger stereotype: women as calculating and materialistic |
| Q8 | Q8 | Q5 | 0.274 | making fun of feminists |
| Q8 | Q8 | Q4 | 0.242 | memes ridiculing the women's rights movement or its supporters |
| Q8 | Q8 | Q4 | 0.201 | content that sneers at feminism and equality activism |
| Q9 | Q9 | Q5 | 0.096 | slut-shaming |
| Q9 | Q9 | Q12 | 0.051 | memes attacking women for their sex lives or number of partners |
| Q9 | Q9 | Q3 | 0.082 | content that condemns women for their sexual choices |
| Q10 | Q5 | Q10 | 0.053 | jokes that make hitting women seem acceptable |
| Q10 | Q10 | Q9 | 0.146 | content approving of or trivialising physical abuse of women |
| Q10 | Q10 | Q5 | 0.117 | memes that treat violence toward women as normal or deserved |
| Q11 | Q11 | Q6 | 0.342 | women are crazy, hysterical or overly emotional |
| Q11 | Q11 | Q4 | 0.218 | memes framing women as irrational and unable to control their feelings |
| Q11 | Q11 | Q1 | 0.102 | the stereotype that women are moody and illogical |
| Q12 | Q12 | Q7 | 0.163 | women as a prize men earn or a sex reward |
| Q12 | Q12 | Q9 | 0.145 | memes presenting women as always available for sex |
| Q12 | Q9 | Q3 | 0.013 | content that frames women as sexual trophies for men |
