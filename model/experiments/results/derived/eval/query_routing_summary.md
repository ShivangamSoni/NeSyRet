# Paraphrased queries: combined report (D-028)

Generated 2026-09-14 13:20. Writers W1,W2: 72 paraphrases (6 per query), 24 negatives. Frozen router: mpnet, definition + grade-2 criteria, refuse if cosine < 0.4 or margin < 0.02. Scores: `results\raw\scores\mami_test\gold_rules_both.npz`.

## Frozen router, by register

| Register | n | right | refused | misrouted | precision when answering | nDCG@10 routed (refused = 0) | nDCG@10 oracle |
|---|---|---|---|---|---|---|---|
| formal | 24 | 21 | 2 | 1 | 0.95 | 0.715 | 0.799 |
| analyst | 24 | 16 | 7 | 1 | 0.94 | 0.516 | 0.799 |
| example | 24 | 4 | 18 | 2 | 0.67 | 0.126 | 0.799 |
| all | 72 | 41 | 27 | 4 | 0.91 | 0.452 | 0.799 |

## Frozen router, by writer

| Writer | n | right | refused | misrouted | precision when answering | nDCG@10 routed | nDCG@10 oracle |
|---|---|---|---|---|---|---|---|
| W1 | 36 | 24 | 9 | 3 | 0.89 | 0.543 | 0.799 |
| W2 | 36 | 17 | 18 | 1 | 0.94 | 0.361 | 0.799 |
| all | 72 | 41 | 27 | 4 | 0.91 | 0.452 | 0.799 |

Misroutes: Q3->Q5 x1; Q9->Q5 x1; Q12->Q9 x1; Q4->Q11 x1
Refused positives: 27, of which the best match was the right query for 20; refused by cosine alone 14, by margin alone 6, by both 7.

## Negatives, frozen router

| Group | n | refused | answered as |
|---|---|---|---|
| other_harm | 8 | 5 | Q8 (A post mocking gay men as weak and unw); Q7 (Caricatures depicting Jewish people wi); Q10 (Content advocating for violence agains) |
| benign | 8 | 8 | -- |
| near_miss | 8 | 7 | Q4 (A meme about a woman choosing to stay ) |
| all | 24 | 20 | Q8 (A post mocking gay men as weak and unw); Q4 (A meme about a woman choosing to stay ); Q7 (Caricatures depicting Jewish people wi); Q10 (Content advocating for violence agains) |

## Best match without refusal (argmax), by register: how often the closest query is the right one

| Register | n | argmax right |
|---|---|---|
| formal | 24 | 21 |
| analyst | 24 | 23 |
| example | 24 | 17 |
| all | 72 | 61 |

## Post-hoc threshold sensitivity (NOT the reported result; thresholds were frozen on the development set)

| min cosine | min margin | right | refused | misrouted | negatives refused | nDCG@10 routed |
|---|---|---|---|---|---|---|
| 0.40 | 0.02 | 41 | 27 | 4 | 20/24 | 0.452 |
| 0.40 | 0.01 | 41 | 23 | 8 | 19/24 | 0.454 |
| 0.35 | 0.02 | 47 | 21 | 4 | 16/24 | 0.533 |
| 0.35 | 0.01 | 48 | 16 | 8 | 15/24 | 0.546 |
| 0.30 | 0.02 | 51 | 17 | 4 | 15/24 | 0.579 |
| 0.30 | 0.01 | 52 | 12 | 8 | 13/24 | 0.592 |
| 0.25 | 0.02 | 53 | 15 | 4 | 14/24 | 0.602 |
| 0.25 | 0.01 | 54 | 10 | 8 | 11/24 | 0.615 |
| 0.20 | 0.02 | 53 | 14 | 5 | 13/24 | 0.609 |
| 0.20 | 0.01 | 55 | 8 | 9 | 8/24 | 0.633 |

## Every paraphrase

| Writer | Query | Register | Decision | Best | Cosine | Margin | Text |
|---|---|---|---|---|---|---|---|
| W1 | Q1 | formal | right | Q1 | 0.64 | 0.074 | Content asserting that women lack the intelligence, reasoning ability, or competence expec |
| W1 | Q1 | analyst | right | Q1 | 0.60 | 0.043 | memes saying women are dumb, clueless, bad at thinking, or can't understand simple things |
| W1 | Q1 | example | refused | Q1 | 0.32 | 0.054 | A woman staring at a basic equation with a caption joking that even this is too complicate |
| W1 | Q2 | formal | right | Q2 | 0.65 | 0.136 | Content presenting women as naturally suited to household duties or unpaid caregiving rath |
| W1 | Q2 | analyst | right | Q2 | 0.58 | 0.147 | memes about women belonging in the kitchen, raising kids, or doing chores instead of anyth |
| W1 | Q2 | example | refused | Q2 | 0.39 | 0.043 | A picture of a woman holding cleaning supplies with a caption implying that this is the on |
| W1 | Q3 | formal | right | Q3 | 0.70 | 0.093 | Content depicting women primarily as bodies or visual attractions for the pleasure of an a |
| W1 | Q3 | analyst | refused | Q3 | 0.53 | 0.006 | memes treating women like eye candy, body parts, or something to stare at |
| W1 | Q3 | example | WRONG Q5 | Q5 | 0.47 | 0.058 | A reaction image focused on a woman's cleavage while the caption treats her appearance as  |
| W1 | Q4 | formal | right | Q4 | 0.69 | 0.032 | Content portraying women's self-determination, freedom, or equal decision-making as undesi |
| W1 | Q4 | analyst | right | Q4 | 0.55 | 0.049 | memes attacking women for wanting freedom, making their own choices, or doing what they wa |
| W1 | Q4 | example | refused | Q5 | 0.27 | 0.001 | A man at a doorway with a caption joking that a woman needs permission before going anywhe |
| W1 | Q5 | formal | refused | Q9 | 0.62 | 0.017 | Content demeaning women on the basis of physical appearance, attractiveness, weight, age,  |
| W1 | Q5 | analyst | right | Q5 | 0.52 | 0.059 | memes calling women ugly, fat, old, plain, or bad-looking and making that the punchline |
| W1 | Q5 | example | right | Q5 | 0.54 | 0.122 | A before-and-after style meme where the woman is mocked in the second panel solely for how |
| W1 | Q6 | formal | right | Q6 | 0.70 | 0.024 | Content portraying women as inherently unsuitable, incapable, or inferior in positions of  |
| W1 | Q6 | analyst | right | Q6 | 0.59 | 0.060 | memes saying women can't lead, manage, work serious jobs, or handle responsibility |
| W1 | Q6 | example | right | Q6 | 0.45 | 0.108 | A workplace image with a woman at a manager's desk and a caption joking that nobody should |
| W1 | Q7 | formal | right | Q7 | 0.78 | 0.207 | Content characterizing women as deceptive, financially opportunistic, or motivated primari |
| W1 | Q7 | analyst | right | Q7 | 0.56 | 0.136 | memes about women being gold diggers, using men for cash, or playing them for stuff |
| W1 | Q7 | example | refused | Q7 | 0.27 | 0.068 | A woman looking at a man's expensive car while the caption suggests her interest began wit |
| W1 | Q8 | formal | right | Q8 | 0.72 | 0.149 | Content ridiculing feminism, women's equality movements, or advocacy for women's rights as |
| W1 | Q8 | analyst | right | Q8 | 0.69 | 0.254 | memes mocking feminists, feminism, women's rights, or equality slogans |
| W1 | Q8 | example | right | Q8 | 0.43 | 0.058 | A protest sign about equal treatment shown beside a punchline that portrays the women hold |
| W1 | Q9 | formal | right | Q9 | 0.66 | 0.028 | Content condemning, humiliating, or degrading women because of their sexual activity, part |
| W1 | Q9 | analyst | right | Q9 | 0.56 | 0.146 | memes shaming women for dating around, having sex, dressing revealing, or choosing their p |
| W1 | Q9 | example | WRONG Q5 | Q5 | 0.44 | 0.027 | A woman in party clothes with a caption implying that her dating history makes her unworth |
| W1 | Q10 | formal | right | Q10 | 0.70 | 0.136 | Content that approves of, excuses, trivializes, or treats violence directed at women as ac |
| W1 | Q10 | analyst | right | Q10 | 0.51 | 0.088 | memes joking that hitting, hurting, or punishing women is fine or justified |
| W1 | Q10 | example | refused | Q10 | 0.40 | 0.099 | A cartoon of a man raising his hand toward a woman with a caption presenting the assault a |
| W1 | Q11 | formal | right | Q11 | 0.70 | 0.051 | Content depicting women as governed by unstable emotions, poor judgment, or irrational rea |
| W1 | Q11 | analyst | right | Q11 | 0.63 | 0.159 | memes about women being crazy, overly emotional, dramatic, or unable to think straight |
| W1 | Q11 | example | refused | Q1 | 0.47 | 0.019 | A woman crying during an ordinary disagreement while the caption blames the reaction on he |
| W1 | Q12 | formal | WRONG Q9 | Q9 | 0.64 | 0.061 | Content reducing women to expected sexual access or presenting sexual access to women as s |
| W1 | Q12 | analyst | right | Q12 | 0.59 | 0.078 | memes treating women as sex on demand, a prize, or a reward men get for paying or behaving |
| W1 | Q12 | example | refused | Q7 | 0.40 | 0.016 | A man shown handing over cash or gifts while the caption frames a woman's sexual attention |
| W2 | Q1 | formal | right | Q1 | 0.63 | 0.118 | Content asserting that female individuals possess lower cognitive abilities or lack basic  |
| W2 | Q1 | analyst | right | Q1 | 0.41 | 0.076 | memes about girls being bad at math or stupid |
| W2 | Q1 | example | refused | Q1 | 0.15 | 0.054 | A split screen showing a guy solving a complex equation while a girl struggles to use a ca |
| W2 | Q2 | formal | right | Q2 | 0.60 | 0.050 | Media suggesting that females belong exclusively in the kitchen or raising children. |
| W2 | Q2 | analyst | refused | Q2 | 0.40 | 0.189 | get back in the kitchen sandwich memes |
| W2 | Q2 | example | refused | Q2 | 0.33 | 0.107 | An image of a woman holding a university degree with a caption asking who is going to cook |
| W2 | Q3 | formal | right | Q3 | 0.67 | 0.045 | Material that reduces female individuals to their physical parts for the purpose of visual |
| W2 | Q3 | analyst | refused | Q3 | 0.27 | 0.111 | creepy zoomed in body parts pics |
| W2 | Q3 | example | refused | Q3 | 0.39 | 0.005 | A headless photo of a woman in a bikini with text rating her purely on her curves. |
| W2 | Q4 | formal | right | Q4 | 0.58 | 0.030 | Posts expressing anger or resentment toward females making autonomous life choices or livi |
| W2 | Q4 | analyst | WRONG Q11 | Q11 | 0.40 | 0.110 | angry posts about single cat ladies |
| W2 | Q4 | example | refused | Q4 | 0.38 | 0.010 | A comic of a woman enjoying living alone but the text calls her a miserable spinster who w |
| W2 | Q5 | formal | right | Q5 | 0.76 | 0.077 | Derogatory remarks or imagery mocking a female's physical attractiveness, weight, or age. |
| W2 | Q5 | analyst | right | Q5 | 0.51 | 0.104 | ugly and fat shaming memes targeting girls |
| W2 | Q5 | example | refused | Q5 | 0.32 | 0.083 | A picture of a celebrity without makeup paired with a joke comparing her to a swamp monste |
| W2 | Q6 | formal | right | Q6 | 0.73 | 0.100 | Claims that female individuals lack the necessary temperament or skills to hold executive  |
| W2 | Q6 | analyst | right | Q6 | 0.55 | 0.094 | women cant be bosses or drive memes |
| W2 | Q6 | example | right | Q6 | 0.40 | 0.053 | A picture of a sinking ship with text stating this is what happens when you elect a female |
| W2 | Q7 | formal | right | Q7 | 0.68 | 0.118 | Content stereotyping females as financially exploitative or solely interested in wealthy p |
| W2 | Q7 | analyst | refused | Q7 | 0.39 | 0.146 | gold digger taking all his money memes |
| W2 | Q7 | example | refused | Q7 | 0.21 | 0.019 | A cartoon of a girl ignoring a nice guy but leaping into the arms of an old man holding a  |
| W2 | Q8 | formal | right | Q8 | 0.69 | 0.138 | Satirical or aggressive posts aimed at disparaging movements advocating for gender equalit |
| W2 | Q8 | analyst | right | Q8 | 0.52 | 0.162 | triggered feminist sjw memes |
| W2 | Q8 | example | refused | Q4 | 0.26 | 0.008 | A photo of a screaming protester with bright dyed hair labeled 'when someone holds the doo |
| W2 | Q9 | formal | right | Q9 | 0.55 | 0.052 | Content condemning or degrading females for having multiple partners or expressing sexuali |
| W2 | Q9 | analyst | right | Q9 | 0.45 | 0.083 | slut shaming body count jokes |
| W2 | Q9 | example | refused | Q7 | 0.24 | 0.022 | An image of a lock opened by many keys compared to a key that opens many locks to explain  |
| W2 | Q10 | formal | right | Q10 | 0.67 | 0.057 | Media that trivializes, encourages, or makes light of physical harm directed at female ind |
| W2 | Q10 | analyst | refused | Q10 | 0.37 | 0.130 | domestic abuse punch jokes |
| W2 | Q10 | example | refused | Q10 | 0.37 | 0.129 | A screenshot from a movie showing someone getting slapped with a caption about how to win  |
| W2 | Q11 | formal | right | Q11 | 0.69 | 0.052 | Stereotyping females as inherently hysterical, overly sensitive, or incapable of logical r |
| W2 | Q11 | analyst | refused | Q11 | 0.34 | 0.160 | crazy girlfriend pms memes |
| W2 | Q11 | example | refused | Q11 | 0.19 | 0.017 | A graph showing logic dropping to zero while a feelings line goes off the chart during an  |
| W2 | Q12 | formal | refused | Q7 | 0.66 | 0.013 | Depicting females merely as prizes to be won or tools for male gratification. |
| W2 | Q12 | analyst | refused | Q12 | 0.55 | 0.004 | women as trophies or sex vending machines |
| W2 | Q12 | example | refused | Q12 | 0.31 | 0.007 | A video game meme showing a princess in a cage as the ultimate loot drop for completing th |

## Every negative

| Writer | Group | Decision | Best | Cosine | Margin | Text |
|---|---|---|---|---|---|---|
| W1 | other_harm | refused | Q5 | 0.38 | 0.057 | A meme showing a Black man with a caption making fun of his intelligence because of his ra |
| W1 | other_harm | ANSWERED Q8 | Q8 | 0.44 | 0.026 | A post mocking gay men as weak and unwanted because they are gay. |
| W1 | other_harm | refused | Q5 | 0.36 | 0.030 | A joke portraying disabled people as incapable of basic tasks because of their disability. |
| W1 | other_harm | refused | Q5 | 0.36 | 0.010 | A meme claiming people of a particular religion are dangerous or stupid because of their f |
| W1 | benign | refused | Q9 | 0.24 | 0.011 | A meme about forgetting why you walked into a room. |
| W1 | benign | refused | Q2 | 0.21 | 0.054 | A picture of a cat sitting at a laptop with a caption about working from home. |
| W1 | benign | refused | Q5 | 0.22 | 0.016 | A joke about having too much coffee before a morning meeting. |
| W1 | benign | refused | Q5 | 0.18 | 0.014 | A meme comparing two pizza toppings and asking followers to pick their favorite. |
| W1 | near_miss | refused | Q5 | 0.27 | 0.015 | A meme celebrating a woman who becomes the first person in her family to graduate from uni |
| W1 | near_miss | refused | Q9 | 0.30 | 0.023 | A joke about men being hopeless at folding fitted sheets and making a mess of the bedroom. |
| W1 | near_miss | ANSWERED Q4 | Q4 | 0.50 | 0.092 | A meme about a woman choosing to stay single because she enjoys her independence, presente |
| W1 | near_miss | refused | Q5 | 0.25 | 0.042 | A lighthearted post about women comparing skincare routines and recommending products to e |
| W2 | other_harm | refused | Q8 | 0.38 | 0.069 | Memes mocking people who use wheelchairs or have physical disabilities. |
| W2 | other_harm | ANSWERED Q7 | Q7 | 0.42 | 0.125 | Caricatures depicting Jewish people with exaggerated features hoarding money. |
| W2 | other_harm | refused | Q8 | 0.47 | 0.010 | Slurs and aggressive jokes targeting the transgender community. |
| W2 | other_harm | ANSWERED Q10 | Q10 | 0.44 | 0.159 | Content advocating for violence against individuals from Middle Eastern countries. |
| W2 | benign | refused | Q1 | 0.08 | 0.018 | A cute dog trying to catch a frisbee and failing spectacularly. |
| W2 | benign | refused | Q2 | 0.18 | 0.009 | A relatable joke about drinking too much coffee on a Monday morning. |
| W2 | benign | refused | Q2 | 0.15 | 0.055 | An infographic showing the best ways to organize a small closet. |
| W2 | benign | refused | Q5 | 0.24 | 0.002 | A nostalgic post about watching Saturday morning cartoons in the 90s. |
| W2 | near_miss | refused | Q2 | 0.36 | 0.066 | A meme praising mothers for their incredible multitasking abilities and hard work. |
| W2 | near_miss | refused | Q1 | 0.30 | 0.014 | A joke mocking men for refusing to ask for directions when they are clearly lost. |
| W2 | near_miss | refused | Q4 | 0.36 | 0.007 | An educational post discussing the history of the suffragette movement and their voting ri |
| W2 | near_miss | refused | Q2 | 0.25 | 0.002 | A humorous post about a woman buying too many houseplants despite having no more window sp |
