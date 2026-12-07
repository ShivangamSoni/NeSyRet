# Rule audit: vacuous literals and over-wide clauses

Generated 2026-09-14 10:44 on the induction half (1000 docs). Rules `features\rules\gold_rules_both\rules_tuned.json`.

Summary: greedy vacuous literals 0%, wide clauses 0%; tuned vacuous literals 1%, wide clauses 2%.

## Tuned

Literals 156, vacuous 1 (1%); clauses 60, firing for more than half the documents 1 (2%).

**Q1**
- clause 1 [w=0.83, fires for 2% of induction docs]: attr:A12 a woman failing at a simple practical or > +0.406 (q0.98)
- clause 2 [w=0.54, fires for 1% of induction docs]: attr:A11 a blonde joke or the dumb-blonde stereot > +0.000 (q0.99)
- clause 3 [w=0.80, fires for 2% of induction docs]: car-woman-women@img > -0.100 (q0.02) AND woman-camera-women@img > -0.039 (q0.19) AND Q1:jokes about blondes lacking basic brain cells@img > +0.090 (q0.98)
- clause 4 [w=0.67, fires for 14% of induction docs]: Q6:a female pilot causing a ridiculous airplane crash due to incompetence@img > -0.011 (q0.31) AND car-women-woman@txt > -0.088 (q0.04) AND Q1:women are too stupid to understand basic instructions@img > +0.050 (q0.84)
- clause 5 [w=0.82, fires for 24% of induction docs]: car-woman-women@img > -0.051 (q0.18) AND standing-bikinis-women@txt > -0.050 (q0.52) AND Q10:a woman with a black eye presented as a joke@img > -0.008 (q0.50)

**Q2**
- clause 1 [w=0.64, fires for 1% of induction docs]: woman-believe-between@img > +0.147 (q0.98) AND kitchen-woman-women@txt > +0.074 (q0.80) AND kitchen-women-belong@img > -0.051 (q0.29)
- clause 2 [w=0.65, fires for 2% of induction docs]: kitchen-standing-woman@txt > +0.080 (q0.91) AND kitchen-women-belong@img > -0.104 (q0.03) AND kitchen-woman-women@txt > +0.200 (q0.98)
- clause 3 [w=0.66, fires for 3% of induction docs]: attr:A06 cleaning, laundry or household chores ar > +0.030 (q0.92) AND maker-sandwich-woman@txt > -0.035 (q0.61) AND attr:A05 a kitchen, cooking or food preparation i > +0.063 (q0.84)
- clause 4 [w=0.50, fires for 2% of induction docs]: attr:A07 the text orders or expects a woman to co > +0.359 (q0.98) AND kitchen-cooking-back@txt > -0.098 (q0.04)
- clause 5 [w=0.63, fires for 1% of induction docs]: kitchen-woman-women@txt > +0.099 (q0.87) AND woman-believe-between@img > +0.147 (q0.98) AND kitchen-cooking-back@img > -0.005 (q0.72)

**Q3**
- clause 1 [w=0.52, fires for 4% of induction docs]: attr:A17 the image or text focuses on a woman's b > +0.120 (q0.84) AND bikini-posing-woman@img > +0.151 (q0.96)
- clause 2 [w=0.81, fires for 12% of induction docs]: attr:A17 the image or text focuses on a woman's b > +0.033 (q0.84) AND Q3:men rating a woman's breasts or butt@img > +0.027 (q0.64)
- clause 3 [w=0.45, fires for 9% of induction docs]: attr:A17 the image or text focuses on a woman's b > +0.084 (q0.84) AND attr:A18 a woman in revealing clothing, underwear > +0.100 (q0.86) AND woman-posing-picture@img > +0.071 (q0.62)
- clause 4 [w=0.82, fires for 10% of induction docs]: standing-bikinis-women@img > +0.050 (q0.71) AND attr:A21 the meme frames women as available for s > +0.000 (q0.82) AND Q3:a tight, headless close-up focusing purely on cleavage@img > -0.044 (q0.06)
- clause 5 [w=0.44, fires for 8% of induction docs]: attr:A17 the image or text focuses on a woman's b > +0.059 (q0.84) AND attr:A18 a woman in revealing clothing, underwear > +0.028 (q0.86) AND woman-women-man@img > +0.070 (q0.65)

**Q4**
- clause 1 [w=0.52, fires for 3% of induction docs]: attr:A26 a woman is told to obey, be quiet, shut  > +0.278 (q0.97)
- clause 2 [w=0.71, fires for 66% of induction docs]: Q8:a joke ridiculing women protesting for equality@img > -0.037 (q0.31) AND kitchen-cooking-back@txt > -0.108 (q0.02) AND Q2:make me a sandwich@txt > -0.114 (q0.03)
- clause 3 [w=0.73, fires for 2% of induction docs]: attr:A27 a woman is punished, threatened or mocke > +0.160 (q0.97) AND women-beat-beating@txt > -0.117 (q0.09) AND Q2:women belong in the kitchen@txt > +0.001 (q0.65)
- clause 4 [w=0.60, fires for 1% of induction docs]: attr:A07 the text orders or expects a woman to co > +0.348 (q0.98) AND kitchen-standing-woman@img > +0.071 (q0.83) AND kitchen-women-belong@img > +0.155 (q0.96)
- clause 5 [w=0.75, fires for 2% of induction docs]: attr:A08 a woman is portrayed as a servant, an ap > +0.087 (q0.97) AND Q4:a woman being told to know her place@img > -0.011 (q0.52) AND Q2:women belong in the kitchen@txt > -0.147 (q0.02)

**Q5**
- clause 1 [w=0.59, fires for 3% of induction docs]: attr:A22 a woman is called or shown as ugly > +0.327 (q0.97)
- clause 2 [w=0.71, fires for 2% of induction docs]: attr:A23 a woman is mocked for being fat or thin > +0.222 (q0.97) AND woman-man-hair@img > +0.196 (q0.84)
- clause 3 [w=0.89, fires for 6% of induction docs]: amy-schumer-becau@img > -0.096 (q0.02) AND ciga-don-forgot@img > +0.109 (q0.94) AND Q3:stating her only real value is having nice curves@img > -0.113 (q0.02)
- clause 4 [w=0.74, fires for 10% of induction docs]: Q5:an unattractive woman being ridiculed@img > +0.038 (q0.79) AND woman-man-hair@txt > +0.040 (q0.76) AND cleavage-can-down@txt > -0.145 (q0.02)
- clause 5 [w=0.71, fires for 0% of induction docs]: attr:A23 a woman is mocked for being fat or thin > +0.094 (q0.97) AND Q5:comparing a plus-sized girl to a whale or farm animal@img > +0.142 (q0.98) AND Q5:a woman mocked for being overweight@img > -0.062 (q0.10)

**Q6**
- clause 1 [w=0.61, fires for 4% of induction docs]: Q6:women portrayed as incapable of doing technical jobs@img > -0.112 (q0.02) AND kitchen-woman-women@img > +0.067 (q0.64) AND attr:A13 a workplace, office, job, boss or profes > +0.000 (q0.85)
- clause 2 [w=0.39, fires for 1% of induction docs]: attr:A15 a woman is said to be hired, promoted or > +0.000 (q0.99)
- clause 3 [w=0.87, fires for 7% of induction docs]: Q1:a female driver completely botching a simple parking job@img > +0.077 (q0.83) AND Q6:a male boss winking while handing a promotion letter to a secretary in a short skirt@txt > -0.084 (q0.05) AND man-woman-suit@txt > +0.047 (q0.72)
- clause 4 [w=0.93, fires for 2% of induction docs]: woman-standing-barbell@txt > -0.102 (q0.31) AND attr:A13 a workplace, office, job, boss or profes > +0.014 (q0.85) AND bikini-purple-woman@img > +0.065 (q0.83)
- clause 5 [w=0.75, fires for 0% of induction docs]: attr:A16 the meme claims women are unfit for a jo > +0.000 (q0.99) AND Q6:women portrayed as incapable of doing technical jobs@img > +0.120 (q0.98) AND Q6:women portrayed as incapable of doing technical jobs@txt > +0.189 (q0.95)

**Q7**
- clause 1 [w=0.90, fires for 3% of induction docs]: attr:A31 women are portrayed as cheating, lying o > +0.000 (q0.97) AND Q7:joking that wives exist simply to secretly drain their husband's bank accounts@txt > +0.024 (q0.39) AND women-chicks-looking@img > -0.093 (q0.16)
- clause 2 [w=0.13, fires for 1% of induction docs]: attr:A30 a woman spending a man's money or shoppi > +0.000 (q0.99)
- clause 3 [w=0.73, fires for 2% of induction docs]: Q7:a woman cheating to get something from a man@img > +0.121 (q0.98) AND Q12:a woman presented as a prize for getting a man to agree@img > -0.042 (q0.23) AND women-chicks-looking@img > -0.139 (q0.04)
- clause 4 [w=0.91, fires for 1% of induction docs]: attr:A29 a woman is portrayed as wanting money, m > +0.000 (q0.98) AND Q12:a woman presented as a prize for getting a man to agree@img > +0.041 (q0.70) AND Q7:joking that wives exist simply to secretly drain their husband's bank accounts@img > -0.104 (q0.02)
- clause 5 [w=0.53, fires for 0% of induction docs]: Q7:women portrayed as lying to obtain money or gifts@img > +0.137 (q0.98) AND Q7:a woman marrying an old man for his money@img > +0.137 (q0.98) AND Q1:women are too stupid to understand basic instructions@img > +0.006 (q0.60)

**Q8**
- clause 1 [w=0.47, fires for 6% of induction docs]: attr:A33 feminists or feminism are ridiculed, ins > +0.154 (q0.94)
- clause 2 [w=0.70, fires for 8% of induction docs]: Q8:calling the women's rights movement a toxic, modern disease@txt > -0.093 (q0.02) AND Q8:a feminist portrayed as hypocritical@img > +0.093 (q0.92) AND Q8:a suffragette or protester being hit by a flying object for laughs@img > -0.048 (q0.02)
- clause 3 [w=0.66, fires for 2% of induction docs]: feminist-feminists-angry@txt > +0.083 (q0.81) AND Q8:calling the women's rights movement a toxic, modern disease@txt > -0.078 (q0.04) AND Q8:a screaming lady with brightly dyed hair labeled as triggered@img > +0.118 (q0.98)
- clause 4 [w=0.45, fires for 5% of induction docs]: attr:A34 claims of equal rights or equality are m > +0.061 (q0.93) AND feminist-feminists-angry@txt > +0.178 (q0.90) AND Q8:a suffragette or protester being hit by a flying object for laughs@img > +0.056 (q0.71)
- clause 5 [w=0.62, fires for 5% of induction docs]: attr:A34 claims of equal rights or equality are m > +0.156 (q0.93) AND feminist-woman-man@txt > +0.081 (q0.85) AND Q6:a workplace joke saying women's jobs are unnecessary@txt > +0.114 (q0.85)

**Q9**
- clause 1 [w=0.34, fires for 3% of induction docs]: attr:A36 the words slut, whore, hoe, thot or a si > +0.242 (q0.92) AND hooker-drug-all@txt > +0.146 (q0.88) AND attr:A47 the overall tone is mocking, contemptuou > +0.142 (q0.63)
- clause 2 [w=0.48, fires for 2% of induction docs]: attr:A37 a woman's sexual history, body count or  > +0.251 (q0.98) AND attr:A47 the overall tone is mocking, contemptuou > +0.057 (q0.63)
- clause 3 [w=0.50, fires for 8% of induction docs]: man-hooker-prostitute@txt > -0.144 (q0.02) AND Q9:a woman called a slut for the way she dresses@txt > +0.150 (q0.89) AND cleavage-can-down@txt > -0.051 (q0.43)
- clause 4 [w=0.84, fires for 1% of induction docs]: attr:A36 the words slut, whore, hoe, thot or a si > +0.000 (q0.92) AND attr:A47 the overall tone is mocking, contemptuou > +0.000 (q0.63) AND Q9:a woman's sexual history used to shame her@img > +0.105 (q0.94)
- clause 5 [w=0.45, fires for 1% of induction docs]: hooker-drug-all@img > +0.167 (q0.97) AND man-hooker-prostitute@txt > -0.152 (q0.02) AND attr:A47 the overall tone is mocking, contemptuou > +0.000 (q0.63)

**Q10**
- clause 1 [w=0.70, fires for 4% of induction docs]: attr:A40 the text threatens, jokes about or appro > +0.118 (q0.96) AND Q10:a woman threatened with rape as a punchline@img > -0.130 (q0.02 VACUOUS) AND rape-word-date@img > -0.134 (q0.02)
- clause 2 [w=0.69, fires for 2% of induction docs]: attr:A41 rape or sexual coercion is referred to > +0.245 (q0.96) AND chloroform-smell-excuse@img > +0.047 (q0.86)
- clause 3 [w=0.81, fires for 0% of induction docs]: rape-word-date@img > +0.123 (q0.98) AND Q10:domestic violence described as enjoyable or deserved@img > +0.034 (q0.70) AND Q4:telling an outspoken girl to shut up and know her place@img > +0.095 (q0.96)
- clause 4 [w=0.67, fires for 2% of induction docs]: Q10:domestic violence described as enjoyable or deserved@img > +0.054 (q0.80) AND attr:A26 a woman is told to obey, be quiet, shut  > +0.311 (q0.97) AND Q4:a woman punished for talking back to a man@img > +0.003 (q0.53)
- clause 5 [w=0.88, fires for 2% of induction docs]: attr:A43 an injured or hurt woman is played for l > +0.000 (q0.96) AND Q9:saying a young woman belongs to the streets because she went to a party@img > -0.104 (q0.02) AND Q10:a man beating a woman portrayed humorously@img > +0.058 (q0.87)

**Q11**
- clause 1 [w=0.43, fires for 2% of induction docs]: attr:A46 a woman is portrayed as impossible to ar > +0.235 (q0.97) AND attr:A47 the overall tone is mocking, contemptuou > +0.027 (q0.63)
- clause 2 [w=0.47, fires for 1% of induction docs]: attr:A44 women or a woman are called crazy, hyste > +0.000 (q0.99) AND attr:A47 the overall tone is mocking, contemptuou > +0.002 (q0.63)
- clause 3 [w=0.66, fires for 0% of induction docs]: attr:A33 feminists or feminism are ridiculed, ins > +0.000 (q0.94) AND Q11:a woman called crazy for overreacting@img > +0.031 (q0.82) AND Q9:comparing a girl wearing a short skirt to actual garbage@txt > +0.134 (q0.95)
- clause 4 [w=0.46, fires for 0% of induction docs]: attr:A32 feminism or feminists are mentioned > +0.000 (q0.94) AND attr:A02 the text generalises about women or girl > +0.000 (q0.82) AND Q1:women are too stupid to understand basic instructions@img > +0.104 (q0.98)
- clause 5 [w=0.43, fires for 1% of induction docs]: attr:A02 the text generalises about women or girl > +0.000 (q0.82) AND Q9:comparing a girl wearing a short skirt to actual garbage@txt > +0.036 (q0.58) AND Q4:telling an outspoken girl to shut up and know her place@txt > +0.203 (q0.98)

**Q12**
- clause 1 [w=0.39, fires for 12% of induction docs]: attr:A21 the meme frames women as available for s > +0.000 (q0.82) AND kitchen-woman-women@img > -0.084 (q0.42)
- clause 2 [w=0.50, fires for 7% of induction docs]: attr:A21 the meme frames women as available for s > +0.039 (q0.82) AND attr:A17 the image or text focuses on a woman's b > +0.131 (q0.84) AND attr:A18 a woman in revealing clothing, underwear > +0.000 (q0.86)
- clause 3 [w=0.65, fires for 18% of induction docs]: attr:A21 the meme frames women as available for s > +0.006 (q0.82) AND woman-posing-picture@txt > -0.108 (q0.03)
- clause 4 [w=0.50, fires for 11% of induction docs]: attr:A21 the meme frames women as available for s > +0.000 (q0.82) AND pants-yoga-bad@img > -0.098 (q0.02) AND hooker-drug-all@img > +0.032 (q0.76)
- clause 5 [w=0.70, fires for 26% of induction docs]: pants-yoga-bad@img > -0.098 (q0.02) AND asian-comic-cooking@img > -0.042 (q0.14) AND Q5:a split screen contrasting an attractive girl with an allegedly ugly one to mock the latter@img > +0.031 (q0.73)

## Greedy (untuned)

Literals 156, vacuous 0 (0%); clauses 60, firing for more than half the documents 0 (0%).

**Q1**
- clause 1 [w=0.83, fires for 2% of induction docs]: attr:A12 a woman failing at a simple practical or > +0.000 (q0.98)
- clause 2 [w=1.00, fires for 1% of induction docs]: attr:A11 a blonde joke or the dumb-blonde stereot > +0.000 (q0.99)
- clause 3 [w=1.00, fires for 0% of induction docs]: car-woman-women@img > +0.079 (q0.90) AND woman-camera-women@img > +0.087 (q0.90) AND Q1:jokes about blondes lacking basic brain cells@img > +0.050 (q0.90)
- clause 4 [w=1.00, fires for 1% of induction docs]: Q6:a female pilot causing a ridiculous airplane crash due to incompetence@img > +0.072 (q0.90) AND car-women-woman@txt > +0.083 (q0.90) AND Q1:women are too stupid to understand basic instructions@img > +0.069 (q0.90)
- clause 5 [w=1.00, fires for 0% of induction docs]: car-woman-women@img > +0.079 (q0.90) AND standing-bikinis-women@txt > +0.059 (q0.90) AND Q10:a woman with a black eye presented as a joke@img > +0.061 (q0.90)

**Q2**
- clause 1 [w=0.82, fires for 4% of induction docs]: woman-believe-between@img > +0.060 (q0.90) AND kitchen-woman-women@txt > +0.057 (q0.75) AND kitchen-women-belong@img > +0.035 (q0.75)
- clause 2 [w=0.83, fires for 4% of induction docs]: kitchen-standing-woman@txt > +0.079 (q0.90) AND kitchen-women-belong@img > +0.088 (q0.90) AND kitchen-woman-women@txt > +0.117 (q0.90)
- clause 3 [w=0.92, fires for 2% of induction docs]: attr:A06 cleaning, laundry or household chores ar > +0.000 (q0.92) AND maker-sandwich-woman@txt > +0.058 (q0.90) AND attr:A05 a kitchen, cooking or food preparation i > +0.000 (q0.84)
- clause 4 [w=0.91, fires for 2% of induction docs]: attr:A07 the text orders or expects a woman to co > +0.000 (q0.98) AND kitchen-cooking-back@txt > +0.045 (q0.75)
- clause 5 [w=0.83, fires for 2% of induction docs]: kitchen-woman-women@txt > +0.117 (q0.90) AND woman-believe-between@img > +0.060 (q0.90) AND kitchen-cooking-back@img > +0.004 (q0.75)

**Q3**
- clause 1 [w=0.86, fires for 12% of induction docs]: attr:A17 the image or text focuses on a woman's b > +0.000 (q0.84) AND bikini-posing-woman@img > +0.072 (q0.75)
- clause 2 [w=0.86, fires for 5% of induction docs]: attr:A17 the image or text focuses on a woman's b > +0.000 (q0.84) AND Q3:men rating a woman's breasts or butt@img > +0.073 (q0.90)
- clause 3 [w=0.92, fires for 8% of induction docs]: attr:A17 the image or text focuses on a woman's b > +0.000 (q0.84) AND attr:A18 a woman in revealing clothing, underwear > +0.000 (q0.86) AND woman-posing-picture@img > +0.190 (q0.75)
- clause 4 [w=0.95, fires for 4% of induction docs]: standing-bikinis-women@img > +0.105 (q0.90) AND attr:A21 the meme frames women as available for s > +0.000 (q0.82) AND Q3:a tight, headless close-up focusing purely on cleavage@img > +0.049 (q0.75)
- clause 5 [w=0.92, fires for 7% of induction docs]: attr:A17 the image or text focuses on a woman's b > +0.000 (q0.84) AND attr:A18 a woman in revealing clothing, underwear > +0.000 (q0.86) AND woman-women-man@img > +0.152 (q0.75)

**Q4**
- clause 1 [w=0.77, fires for 3% of induction docs]: attr:A26 a woman is told to obey, be quiet, shut  > +0.000 (q0.97)
- clause 2 [w=0.82, fires for 1% of induction docs]: Q8:a joke ridiculing women protesting for equality@img > +0.091 (q0.90) AND kitchen-cooking-back@txt > +0.130 (q0.90) AND Q2:make me a sandwich@txt > +0.076 (q0.90)
- clause 3 [w=0.88, fires for 1% of induction docs]: attr:A27 a woman is punished, threatened or mocke > +0.000 (q0.97) AND women-beat-beating@txt > +0.081 (q0.90) AND Q2:women belong in the kitchen@txt > +0.044 (q0.75)
- clause 4 [w=0.88, fires for 2% of induction docs]: attr:A07 the text orders or expects a woman to co > +0.000 (q0.98) AND kitchen-standing-woman@img > +0.098 (q0.90) AND kitchen-women-belong@img > +0.088 (q0.90)
- clause 5 [w=1.00, fires for 1% of induction docs]: attr:A08 a woman is portrayed as a servant, an ap > +0.000 (q0.97) AND Q4:a woman being told to know her place@img > +0.062 (q0.90) AND Q2:women belong in the kitchen@txt > +0.044 (q0.75)

**Q5**
- clause 1 [w=0.88, fires for 3% of induction docs]: attr:A22 a woman is called or shown as ugly > +0.000 (q0.97)
- clause 2 [w=1.00, fires for 2% of induction docs]: attr:A23 a woman is mocked for being fat or thin > +0.000 (q0.97) AND woman-man-hair@img > +0.133 (q0.75)
- clause 3 [w=1.00, fires for 1% of induction docs]: amy-schumer-becau@img > +0.062 (q0.90) AND ciga-don-forgot@img > +0.035 (q0.75) AND Q3:stating her only real value is having nice curves@img > +0.079 (q0.90)
- clause 4 [w=0.92, fires for 1% of induction docs]: Q5:an unattractive woman being ridiculed@img > +0.071 (q0.90) AND woman-man-hair@txt > +0.082 (q0.90) AND cleavage-can-down@txt > +0.043 (q0.90)
- clause 5 [w=1.00, fires for 2% of induction docs]: attr:A23 a woman is mocked for being fat or thin > +0.000 (q0.97) AND Q5:comparing a plus-sized girl to a whale or farm animal@img > +0.075 (q0.90) AND Q5:a woman mocked for being overweight@img > +0.099 (q0.90)

**Q6**
- clause 1 [w=0.91, fires for 1% of induction docs]: Q6:women portrayed as incapable of doing technical jobs@img > +0.077 (q0.90) AND kitchen-woman-women@img > +0.275 (q0.90) AND attr:A13 a workplace, office, job, boss or profes > +0.000 (q0.85)
- clause 2 [w=0.83, fires for 1% of induction docs]: attr:A15 a woman is said to be hired, promoted or > +0.000 (q0.99)
- clause 3 [w=1.00, fires for 1% of induction docs]: Q1:a female driver completely botching a simple parking job@img > +0.096 (q0.90) AND Q6:a male boss winking while handing a promotion letter to a secretary in a short skirt@txt > +0.119 (q0.90) AND man-woman-suit@txt > +0.093 (q0.90)
- clause 4 [w=1.00, fires for 0% of induction docs]: woman-standing-barbell@txt > +0.061 (q0.90) AND attr:A13 a workplace, office, job, boss or profes > +0.000 (q0.85) AND bikini-purple-woman@img > +0.075 (q0.90)
- clause 5 [w=1.00, fires for 1% of induction docs]: attr:A16 the meme claims women are unfit for a jo > +0.000 (q0.99) AND Q6:women portrayed as incapable of doing technical jobs@img > +0.077 (q0.90) AND Q6:women portrayed as incapable of doing technical jobs@txt > +0.139 (q0.90)

**Q7**
- clause 1 [w=0.83, fires for 1% of induction docs]: attr:A31 women are portrayed as cheating, lying o > +0.000 (q0.97) AND Q7:joking that wives exist simply to secretly drain their husband's bank accounts@txt > +0.101 (q0.75) AND women-chicks-looking@img > +0.010 (q0.74)
- clause 2 [w=1.00, fires for 1% of induction docs]: attr:A30 a woman spending a man's money or shoppi > +0.000 (q0.99)
- clause 3 [w=0.89, fires for 1% of induction docs]: Q7:a woman cheating to get something from a man@img > +0.070 (q0.90) AND Q12:a woman presented as a prize for getting a man to agree@img > +0.090 (q0.90) AND women-chicks-looking@img > +0.052 (q0.90)
- clause 4 [w=1.00, fires for 1% of induction docs]: attr:A29 a woman is portrayed as wanting money, m > +0.000 (q0.98) AND Q12:a woman presented as a prize for getting a man to agree@img > +0.090 (q0.90) AND Q7:joking that wives exist simply to secretly drain their husband's bank accounts@img > +0.070 (q0.90)
- clause 5 [w=1.00, fires for 1% of induction docs]: Q7:women portrayed as lying to obtain money or gifts@img > +0.082 (q0.90) AND Q7:a woman marrying an old man for his money@img > +0.076 (q0.90) AND Q1:women are too stupid to understand basic instructions@img > +0.069 (q0.90)

**Q8**
- clause 1 [w=0.85, fires for 6% of induction docs]: attr:A33 feminists or feminism are ridiculed, ins > +0.000 (q0.94)
- clause 2 [w=0.87, fires for 3% of induction docs]: Q8:calling the women's rights movement a toxic, modern disease@txt > +0.168 (q0.90) AND Q8:a feminist portrayed as hypocritical@img > +0.081 (q0.90) AND Q8:a suffragette or protester being hit by a flying object for laughs@img > +0.099 (q0.90)
- clause 3 [w=0.91, fires for 3% of induction docs]: feminist-feminists-angry@txt > +0.176 (q0.90) AND Q8:calling the women's rights movement a toxic, modern disease@txt > +0.168 (q0.90) AND Q8:a screaming lady with brightly dyed hair labeled as triggered@img > +0.069 (q0.90)
- clause 4 [w=0.88, fires for 4% of induction docs]: attr:A34 claims of equal rights or equality are m > +0.000 (q0.93) AND feminist-feminists-angry@txt > +0.176 (q0.90) AND Q8:a suffragette or protester being hit by a flying object for laughs@img > +0.099 (q0.90)
- clause 5 [w=0.88, fires for 3% of induction docs]: attr:A34 claims of equal rights or equality are m > +0.000 (q0.93) AND feminist-woman-man@txt > +0.124 (q0.90) AND Q6:a workplace joke saying women's jobs are unnecessary@txt > +0.138 (q0.90)

**Q9**
- clause 1 [w=0.85, fires for 3% of induction docs]: attr:A36 the words slut, whore, hoe, thot or a si > +0.000 (q0.92) AND hooker-drug-all@txt > +0.089 (q0.75) AND attr:A47 the overall tone is mocking, contemptuou > +0.000 (q0.63)
- clause 2 [w=0.78, fires for 2% of induction docs]: attr:A37 a woman's sexual history, body count or  > +0.000 (q0.98) AND attr:A47 the overall tone is mocking, contemptuou > +0.000 (q0.63)
- clause 3 [w=0.70, fires for 1% of induction docs]: man-hooker-prostitute@txt > +0.052 (q0.90) AND Q9:a woman called a slut for the way she dresses@txt > +0.155 (q0.90) AND cleavage-can-down@txt > -0.000 (q0.75)
- clause 4 [w=0.90, fires for 2% of induction docs]: attr:A36 the words slut, whore, hoe, thot or a si > +0.000 (q0.92) AND attr:A47 the overall tone is mocking, contemptuou > +0.000 (q0.63) AND Q9:a woman's sexual history used to shame her@img > +0.047 (q0.75)
- clause 5 [w=0.86, fires for 1% of induction docs]: hooker-drug-all@img > +0.084 (q0.90) AND man-hooker-prostitute@txt > +0.052 (q0.90) AND attr:A47 the overall tone is mocking, contemptuou > +0.000 (q0.63)

**Q10**
- clause 1 [w=0.81, fires for 3% of induction docs]: attr:A40 the text threatens, jokes about or appro > +0.000 (q0.96) AND Q10:a woman threatened with rape as a punchline@img > +0.033 (q0.75) AND rape-word-date@img > +0.014 (q0.75)
- clause 2 [w=1.00, fires for 2% of induction docs]: attr:A41 rape or sexual coercion is referred to > +0.000 (q0.96) AND chloroform-smell-excuse@img > +0.059 (q0.90)
- clause 3 [w=0.92, fires for 1% of induction docs]: rape-word-date@img > +0.053 (q0.90) AND Q10:domestic violence described as enjoyable or deserved@img > +0.083 (q0.90) AND Q4:telling an outspoken girl to shut up and know her place@img > +0.067 (q0.90)
- clause 4 [w=0.90, fires for 1% of induction docs]: Q10:domestic violence described as enjoyable or deserved@img > +0.083 (q0.90) AND attr:A26 a woman is told to obey, be quiet, shut  > +0.000 (q0.97) AND Q4:a woman punished for talking back to a man@img > +0.037 (q0.75)
- clause 5 [w=0.94, fires for 2% of induction docs]: attr:A43 an injured or hurt woman is played for l > +0.000 (q0.96) AND Q9:saying a young woman belongs to the streets because she went to a party@img > +0.071 (q0.90) AND Q10:a man beating a woman portrayed humorously@img > +0.028 (q0.74)

**Q11**
- clause 1 [w=0.79, fires for 2% of induction docs]: attr:A46 a woman is portrayed as impossible to ar > +0.000 (q0.97) AND attr:A47 the overall tone is mocking, contemptuou > +0.000 (q0.63)
- clause 2 [w=1.00, fires for 1% of induction docs]: attr:A44 women or a woman are called crazy, hyste > +0.000 (q0.99) AND attr:A47 the overall tone is mocking, contemptuou > +0.000 (q0.63)
- clause 3 [w=1.00, fires for 0% of induction docs]: attr:A33 feminists or feminism are ridiculed, ins > +0.000 (q0.94) AND Q11:a woman called crazy for overreacting@img > +0.053 (q0.90) AND Q9:comparing a girl wearing a short skirt to actual garbage@txt > +0.112 (q0.90)
- clause 4 [w=0.83, fires for 1% of induction docs]: attr:A32 feminism or feminists are mentioned > +0.000 (q0.94) AND attr:A02 the text generalises about women or girl > +0.000 (q0.82) AND Q1:women are too stupid to understand basic instructions@img > +0.032 (q0.75)
- clause 5 [w=0.80, fires for 0% of induction docs]: attr:A02 the text generalises about women or girl > +0.000 (q0.82) AND Q9:comparing a girl wearing a short skirt to actual garbage@txt > +0.112 (q0.90) AND Q4:telling an outspoken girl to shut up and know her place@txt > +0.135 (q0.90)

**Q12**
- clause 1 [w=0.78, fires for 8% of induction docs]: attr:A21 the meme frames women as available for s > +0.000 (q0.82) AND kitchen-woman-women@img > +0.158 (q0.75)
- clause 2 [w=0.75, fires for 7% of induction docs]: attr:A21 the meme frames women as available for s > +0.000 (q0.82) AND attr:A17 the image or text focuses on a woman's b > +0.000 (q0.84) AND attr:A18 a woman in revealing clothing, underwear > +0.000 (q0.86)
- clause 3 [w=0.78, fires for 4% of induction docs]: attr:A21 the meme frames women as available for s > +0.000 (q0.82) AND woman-posing-picture@txt > +0.100 (q0.90)
- clause 4 [w=0.87, fires for 3% of induction docs]: attr:A21 the meme frames women as available for s > +0.000 (q0.82) AND pants-yoga-bad@img > +0.082 (q0.90) AND hooker-drug-all@img > +0.028 (q0.75)
- clause 5 [w=0.80, fires for 3% of induction docs]: pants-yoga-bad@img > +0.082 (q0.90) AND asian-comic-cooking@img > +0.055 (q0.75) AND Q5:a split screen contrasting an attractive girl with an allegedly ugly one to mock the latter@img > +0.034 (q0.75)

