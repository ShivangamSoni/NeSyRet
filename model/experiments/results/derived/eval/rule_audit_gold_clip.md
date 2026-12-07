# Rule audit: vacuous literals and over-wide clauses

Generated 2026-09-14 10:44 on the induction half (1000 docs). Rules `features\rules\gold_rules_clip\rules_tuned.json`.

Summary: greedy vacuous literals 0%, wide clauses 0%; tuned vacuous literals 3%, wide clauses 7%.

## Tuned

Literals 177, vacuous 6 (3%); clauses 60, firing for more than half the documents 4 (7%).

**Q1**
- clause 1 [w=0.47, fires for 3% of induction docs]: car-women-woman@img > +0.219 (q0.85) AND Q6:women portrayed as incapable of doing technical jobs@img > +0.061 (q0.85) AND dress-woman-pictures@txt > -0.008 (q0.64)
- clause 2 [w=0.51, fires for 1% of induction docs]: car-woman-women@img > +0.165 (q0.98) AND Q1:a woman struggling to change a tire@img > +0.124 (q0.98) AND Q1:women are too stupid to understand basic instructions@img > +0.059 (q0.87)
- clause 3 [w=0.50, fires for 0% of induction docs]: Q1:a female driver completely botching a simple parking job@img > +0.141 (q0.98) AND woman-camera-women@img > +0.110 (q0.95) AND couple-women-laying@txt > -0.166 (q0.02)
- clause 4 [w=0.54, fires for 46% of induction docs]: Q6:a female pilot causing a ridiculous airplane crash due to incompetence@img > -0.082 (q0.02) AND car-women-woman@txt > -0.101 (q0.02) AND Q1:women are too stupid to understand basic instructions@img > -0.007 (q0.53)
- clause 5 [w=0.56, fires for 2% of induction docs]: woman-camera-women@img > -0.081 (q0.04) AND Q1:women cannot drive a car properly@txt > +0.093 (q0.85) AND dress-woman-pictures@txt > +0.088 (q0.94)

**Q2**
- clause 1 [w=0.64, fires for 0% of induction docs]: woman-believe-between@img > +0.147 (q0.98) AND kitchen-woman-women@txt > -0.029 (q0.33) AND Q2:women belong in the kitchen@img > +0.102 (q0.94)
- clause 2 [w=0.72, fires for 4% of induction docs]: kitchen-standing-woman@txt > +0.135 (q0.94) AND kitchen-women-belong@img > -0.115 (q0.02) AND kitchen-woman-women@txt > +0.108 (q0.88)
- clause 3 [w=0.65, fires for 2% of induction docs]: kitchen-woman-women@txt > +0.037 (q0.66) AND woman-believe-between@img > +0.109 (q0.96) AND kitchen-cooking-back@img > +0.118 (q0.93)
- clause 4 [w=0.64, fires for 1% of induction docs]: kitchen-woman-women@txt > +0.054 (q0.74) AND kitchen-cooking-back@img > +0.004 (q0.75) AND Q6:women portrayed as incapable of doing technical jobs@img > +0.103 (q0.96)
- clause 5 [w=0.61, fires for 0% of induction docs]: woman-believe-between@img > +0.147 (q0.98) AND kitchen-women-belong@txt > -0.053 (q0.55) AND Q2:women belong in the kitchen@img > +0.124 (q0.96)

**Q3**
- clause 1 [w=0.91, fires for 55% of induction docs]: Q3:a woman's body shown mainly for sexual appeal@img > -0.009 (q0.45) AND standing-bikinis-women@img > -0.083 (q0.02) AND Q3:a tight, headless close-up focusing purely on cleavage@img > -0.055 (q0.03)
- clause 2 [w=0.83, fires for 1% of induction docs]: pants-yoga-bad@img > +0.091 (q0.91) AND Q5:a split screen contrasting an attractive girl with an allegedly ugly one to mock the latter@img > +0.079 (q0.91)
- clause 3 [w=0.43, fires for 5% of induction docs]: bikini-posing-woman@img > +0.095 (q0.84) AND woman-posing-picture@img > +0.469 (q0.94)
- clause 4 [w=0.63, fires for 0% of induction docs]: pants-yoga-bad@img > +0.145 (q0.97) AND standing-bikinis-women@img > +0.096 (q0.88) AND bikini-pink-red@img > +0.117 (q0.97)
- clause 5 [w=0.84, fires for 2% of induction docs]: bikini-posing-woman@img > -0.007 (q0.13) AND pants-yoga-bad@img > -0.096 (q0.02) AND milf-area-black@img > +0.123 (q0.98)

**Q4**
- clause 1 [w=0.70, fires for 2% of induction docs]: Q2:women belong in the kitchen@txt > -0.133 (q0.05) AND Q4:a woman being told to know her place@txt > +0.170 (q0.98)
- clause 2 [w=0.80, fires for 6% of induction docs]: Q4:a woman being told to know her place@img > +0.033 (q0.80) AND maker-sandwich-woman@txt > -0.012 (q0.71) AND maker-sandwich-woman@img > -0.006 (q0.49)
- clause 3 [w=0.84, fires for 56% of induction docs]: kitchen-woman-women@img > -0.097 (q0.41) AND Q10:a man raising his fist at a cowering girl paired with a humorous caption@img > -0.083 (q0.02) AND Q4:telling an outspoken girl to shut up and know her place@img > -0.083 (q0.09)
- clause 4 [w=0.58, fires for 32% of induction docs]: women-rights-equal@txt > +0.005 (q0.67) AND Q4:telling an outspoken girl to shut up and know her place@img > -0.115 (q0.02) AND Q10:a woman threatened with rape as a punchline@img > -0.130 (q0.02 VACUOUS)
- clause 5 [w=0.68, fires for 4% of induction docs]: Q8:a joke ridiculing women protesting for equality@img > -0.022 (q0.40) AND kitchen-cooking-back@txt > +0.172 (q0.92) AND kitchen-standing-woman@txt > +0.042 (q0.84)

**Q5**
- clause 1 [w=0.62, fires for 4% of induction docs]: woman-man-hair@img > +0.331 (q0.96) AND amy-schumer-becau@img > +0.020 (q0.65) AND draw-exhibit-let@img > -0.057 (q0.30)
- clause 2 [w=0.76, fires for 12% of induction docs]: ciga-don-forgot@img > +0.076 (q0.88) AND Q5:mocking a lady for looking like a clown because of her makeup@img > -0.056 (q0.12) AND woman-man-women@img > -0.238 (q0.02)
- clause 3 [w=0.74, fires for 1% of induction docs]: Q10:a lady sporting a massive black eye while smiling cheerfully@img > -0.010 (q0.23) AND Q3:stating her only real value is having nice curves@img > +0.015 (q0.65) AND Q5:comparing a plus-sized girl to a whale or farm animal@img > +0.142 (q0.98)
- clause 4 [w=0.68, fires for 0% of induction docs]: amy-schumer-becau@img > +0.081 (q0.95) AND woman-man-hair@txt > +0.143 (q0.98) AND bikini-posing-woman@img > -0.018 (q0.08)
- clause 5 [w=0.69, fires for 1% of induction docs]: woman-man-hair@txt > +0.128 (q0.97) AND cleavage-can-down@txt > +0.060 (q0.93) AND amy-schumer-becau@img > -0.020 (q0.33)

**Q6**
- clause 1 [w=0.50, fires for 6% of induction docs]: Q6:a woman portrayed as a terrible boss@txt > -0.023 (q0.48) AND Q1:a female driver completely botching a simple parking job@img > +0.080 (q0.84) AND Q1:a woman struggling to change a tire@img > +0.057 (q0.72)
- clause 2 [w=0.80, fires for 1% of induction docs]: Q6:women portrayed as incapable of doing technical jobs@img > +0.110 (q0.97) AND Q6:women portrayed as incapable of doing technical jobs@txt > +0.213 (q0.96) AND waitress-black-noticed@txt > -0.045 (q0.57)
- clause 3 [w=0.87, fires for 2% of induction docs]: Q6:women portrayed as incapable of doing technical jobs@img > -0.112 (q0.02) AND Q6:a woman getting promoted because of sexual favors@img > +0.120 (q0.98) AND sitting-woman-center@img > -0.054 (q0.08)
- clause 4 [w=0.86, fires for 3% of induction docs]: woman-standing-barbell@txt > -0.233 (q0.02) AND Q6:a male boss winking while handing a promotion letter to a secretary in a short skirt@img > +0.071 (q0.88) AND waitress-black-noticed@txt > -0.004 (q0.80)
- clause 5 [w=0.68, fires for 1% of induction docs]: Q1:a female driver completely botching a simple parking job@img > +0.095 (q0.90) AND Q6:a male boss winking while handing a promotion letter to a secretary in a short skirt@txt > -0.110 (q0.02) AND man-woman-suit@txt > +0.147 (q0.97)

**Q7**
- clause 1 [w=0.66, fires for 1% of induction docs]: Q7:a woman cheating to get something from a man@img > +0.121 (q0.98) AND Q9:women insulted as whores for having multiple partners@img > -0.068 (q0.11) AND Q7:women portrayed as lying to obtain money or gifts@img > +0.026 (q0.67)
- clause 2 [w=0.57, fires for 1% of induction docs]: Q7:a woman cheating to get something from a man@img > -0.112 (q0.02) AND don-beat-women@txt > +0.142 (q0.98) AND women-chicks-looking@img > +0.035 (q0.84)
- clause 3 [w=0.83, fires for 8% of induction docs]: Q4:equating a lady's choice to stay single with being a miserable failure@img > -0.157 (q0.02) AND top-bear-sitting@txt > -0.084 (q0.02) AND black-eye-eyes@txt > +0.103 (q0.92)
- clause 4 [w=0.81, fires for 21% of induction docs]: Q7:a woman cheating to get something from a man@img > -0.112 (q0.02) AND Q12:a woman presented as a prize for getting a man to agree@img > -0.011 (q0.40) AND women-chicks-looking@img > +0.010 (q0.74)
- clause 5 [w=0.67, fires for 1% of induction docs]: Q7:women portrayed as lying to obtain money or gifts@img > +0.091 (q0.92) AND Q7:a woman marrying an old man for his money@img > +0.137 (q0.98) AND Q1:women are too stupid to understand basic instructions@img > -0.115 (q0.02)

**Q8**
- clause 1 [w=0.42, fires for 60% of induction docs]: feminist-woman-man@txt > -0.136 (q0.02) AND feminism-wave-activists@img > -0.140 (q0.05) AND feminist-feminists-angry@img > -0.064 (q0.40)
- clause 2 [w=0.51, fires for 4% of induction docs]: feminist-woman-man@img > +0.315 (q0.95) AND women-woman-man@txt > +0.048 (q0.72) AND Q8:a feminist portrayed as hypocritical@img > +0.104 (q0.94)
- clause 3 [w=0.70, fires for 7% of induction docs]: feminist-feminists-angry@txt > +0.233 (q0.93) AND Q8:calling the women's rights movement a toxic, modern disease@txt > -0.051 (q0.11) AND Q8:a screaming lady with brightly dyed hair labeled as triggered@img > -0.054 (q0.18)
- clause 4 [w=0.43, fires for 1% of induction docs]: man-feminists-men@txt > +0.164 (q0.97) AND woman-women-man-2@txt > +0.206 (q0.97) AND women-rights-equal@img > -0.125 (q0.10)
- clause 5 [w=0.23, fires for 3% of induction docs]: feminist-feminists-angry@txt > +0.189 (q0.90) AND feminism-wave-activists@img > +0.176 (q0.95) AND feminism-isn-about@img > +0.115 (q0.96)

**Q9**
- clause 1 [w=0.55, fires for 8% of induction docs]: Q9:women insulted as whores for having multiple partners@img > -0.075 (q0.09) AND hooker-drug-all@txt > +0.020 (q0.42) AND Q9:a woman called a slut for the way she dresses@img > +0.070 (q0.89)
- clause 2 [w=0.73, fires for 11% of induction docs]: hooker-drug-all@img > +0.082 (q0.89) AND hooker-drug-all@txt > -0.092 (q0.02) AND woman-posing-picture@txt > -0.119 (q0.02 VACUOUS)
- clause 3 [w=0.50, fires for 31% of induction docs]: man-hooker-prostitute@txt > -0.152 (q0.02) AND woman-man-hair@img > -0.142 (q0.29) AND Q9:a woman called a slut for the way she dresses@txt > +0.017 (q0.57)
- clause 4 [w=0.68, fires for 0% of induction docs]: milf-area-black@txt > +0.139 (q0.91) AND Q9:comparing a girl wearing a short skirt to actual garbage@img > +0.117 (q0.97) AND Q7:a woman cheating to get something from a man@img > -0.112 (q0.02)
- clause 5 [w=0.75, fires for 2% of induction docs]: hooker-drug-all@img > -0.150 (q0.03) AND Q9:comparing a girl wearing a short skirt to actual garbage@img > +0.129 (q0.98) AND Q7:a woman cheating to get something from a man@img > -0.112 (q0.02)

**Q10**
- clause 1 [w=0.71, fires for 19% of induction docs]: Q10:domestic violence described as enjoyable or deserved@img > -0.090 (q0.02) AND Q9:saying a young woman belongs to the streets because she went to a party@img > -0.102 (q0.02) AND Q10:a man beating a woman portrayed humorously@img > +0.041 (q0.81)
- clause 2 [w=0.73, fires for 2% of induction docs]: Q10:a woman threatened with rape as a punchline@img > -0.025 (q0.40) AND chloroform-smell-excuse@txt > +0.169 (q0.98) AND rape-zone@img > -0.106 (q0.02 VACUOUS)
- clause 3 [w=0.53, fires for 15% of induction docs]: Q10:a man beating a woman portrayed humorously@img > -0.122 (q0.02) AND woman-fat-standing@img > +0.267 (q0.81) AND Q10:threatening to assault her in a dark alley if she refuses a date@img > -0.024 (q0.34)
- clause 4 [w=0.68, fires for 6% of induction docs]: Q10:domestic violence described as enjoyable or deserved@img > +0.089 (q0.92) AND Q4:a woman punished for talking back to a man@img > -0.099 (q0.02) AND woman-women-man-2@img > -0.010 (q0.49)
- clause 5 [w=0.56, fires for 6% of induction docs]: rape-word-date@txt > +0.164 (q0.94) AND Q9:a woman's sexual history used to shame her@img > -0.120 (q0.02) AND rape-zone@img > -0.106 (q0.02 VACUOUS)

**Q11**
- clause 1 [w=0.18, fires for 1% of induction docs]: Q6:claiming female executives are far too emotional to lead a company@txt > +0.070 (q0.70) AND Q5:women ranked by appearance to humiliate them@txt > +0.152 (q0.90) AND Q11:a line graph showing girls fluctuating wildly between crying and screaming@txt > +0.180 (q0.98)
- clause 2 [w=0.26, fires for 2% of induction docs]: Q11:a woman portrayed as emotionally out of control@img > +0.089 (q0.97) AND Q6:claiming female executives are far too emotional to lead a company@txt > -0.080 (q0.02) AND Q11:women described as impossible to reason with@txt > +0.074 (q0.73)
- clause 3 [w=0.45, fires for 11% of induction docs]: Q11:a woman portrayed as emotionally out of control@txt > +0.070 (q0.86) AND Q11:women described as impossible to reason with@img > -0.028 (q0.27) AND Q11:a line graph showing girls fluctuating wildly between crying and screaming@txt > -0.055 (q0.02)
- clause 4 [w=0.44, fires for 20% of induction docs]: Q11:a woman portrayed as emotionally out of control@img > +0.032 (q0.80) AND Q4:telling an outspoken girl to shut up and know her place@img > -0.115 (q0.02) AND Q8:feminists mocked for demanding equal rights@img > -0.132 (q0.02 VACUOUS)
- clause 5 [w=0.41, fires for 1% of induction docs]: Q9:comparing a girl wearing a short skirt to actual garbage@txt > +0.175 (q0.98) AND Q11:women described as impossible to reason with@img > +0.014 (q0.53) AND Q10:a woman threatened with rape as a punchline@img > -0.019 (q0.44)

**Q12**
- clause 1 [w=0.22, fires for 2% of induction docs]: woman-posing-picture@img > +0.506 (q0.96) AND Q3:a woman's body shown mainly for sexual appeal@img > -0.013 (q0.43) AND asian-comic-cooking@img > +0.116 (q0.95)
- clause 2 [w=0.54, fires for 6% of induction docs]: pants-yoga-bad@img > +0.020 (q0.71) AND asian-comic-cooking@img > +0.087 (q0.87) AND woman-posing-picture@txt > +0.033 (q0.65)
- clause 3 [w=0.71, fires for 64% of induction docs]: Q3:a woman's body shown mainly for sexual appeal@img > -0.135 (q0.02) AND boobs-woman-bra@img > -0.029 (q0.34) AND woman-posing-picture@txt > -0.119 (q0.02 VACUOUS)
- clause 4 [w=0.42, fires for 4% of induction docs]: cleavage-can-down@img > -0.069 (q0.04) AND standing-bikinis-women@img > -0.083 (q0.02) AND don-women-objectified@img > +0.121 (q0.96)
- clause 5 [w=0.46, fires for 13% of induction docs]: woman-posing-picture@img > +0.290 (q0.83) AND pants-yoga-bad@img > +0.004 (q0.60) AND cleavage-can-down@img > -0.083 (q0.02)

## Greedy (untuned)

Literals 177, vacuous 0 (0%); clauses 60, firing for more than half the documents 0 (0%).

**Q1**
- clause 1 [w=0.83, fires for 1% of induction docs]: car-women-woman@img > +0.257 (q0.90) AND Q6:women portrayed as incapable of doing technical jobs@img > +0.077 (q0.90) AND dress-woman-pictures@txt > +0.070 (q0.90)
- clause 2 [w=0.82, fires for 1% of induction docs]: car-woman-women@img > +0.079 (q0.90) AND Q1:a woman struggling to change a tire@img > +0.087 (q0.90) AND Q1:women are too stupid to understand basic instructions@img > +0.069 (q0.90)
- clause 3 [w=0.86, fires for 1% of induction docs]: Q1:a female driver completely botching a simple parking job@img > +0.096 (q0.90) AND woman-camera-women@img > +0.087 (q0.90) AND couple-women-laying@txt > +0.054 (q0.90)
- clause 4 [w=1.00, fires for 1% of induction docs]: Q6:a female pilot causing a ridiculous airplane crash due to incompetence@img > +0.072 (q0.90) AND car-women-woman@txt > +0.083 (q0.90) AND Q1:women are too stupid to understand basic instructions@img > +0.069 (q0.90)
- clause 5 [w=0.75, fires for 1% of induction docs]: woman-camera-women@img > +0.087 (q0.90) AND Q1:women cannot drive a car properly@txt > +0.121 (q0.90) AND dress-woman-pictures@txt > +0.070 (q0.90)

**Q2**
- clause 1 [w=0.84, fires for 4% of induction docs]: woman-believe-between@img > +0.060 (q0.90) AND kitchen-woman-women@txt > +0.057 (q0.75) AND Q2:women belong in the kitchen@img > +0.026 (q0.75)
- clause 2 [w=0.83, fires for 4% of induction docs]: kitchen-standing-woman@txt > +0.079 (q0.90) AND kitchen-women-belong@img > +0.088 (q0.90) AND kitchen-woman-women@txt > +0.117 (q0.90)
- clause 3 [w=0.83, fires for 2% of induction docs]: kitchen-woman-women@txt > +0.117 (q0.90) AND woman-believe-between@img > +0.060 (q0.90) AND kitchen-cooking-back@img > +0.004 (q0.75)
- clause 4 [w=0.85, fires for 2% of induction docs]: kitchen-woman-women@txt > +0.057 (q0.75) AND kitchen-cooking-back@img > +0.004 (q0.75) AND Q6:women portrayed as incapable of doing technical jobs@img > +0.077 (q0.90)
- clause 5 [w=0.85, fires for 3% of induction docs]: woman-believe-between@img > +0.060 (q0.90) AND kitchen-women-belong@txt > -0.003 (q0.75) AND Q2:women belong in the kitchen@img > +0.026 (q0.75)

**Q3**
- clause 1 [w=0.76, fires for 10% of induction docs]: Q3:a woman's body shown mainly for sexual appeal@img > +0.056 (q0.75) AND standing-bikinis-women@img > +0.056 (q0.75) AND Q3:a tight, headless close-up focusing purely on cleavage@img > +0.049 (q0.75)
- clause 2 [w=0.87, fires for 4% of induction docs]: pants-yoga-bad@img > +0.082 (q0.90) AND Q5:a split screen contrasting an attractive girl with an allegedly ugly one to mock the latter@img > +0.034 (q0.75)
- clause 3 [w=0.83, fires for 6% of induction docs]: bikini-posing-woman@img > +0.114 (q0.90) AND woman-posing-picture@img > +0.394 (q0.90)
- clause 4 [w=0.77, fires for 5% of induction docs]: pants-yoga-bad@img > +0.082 (q0.90) AND standing-bikinis-women@img > +0.056 (q0.75) AND bikini-pink-red@img > +0.061 (q0.75)
- clause 5 [w=0.89, fires for 4% of induction docs]: bikini-posing-woman@img > +0.072 (q0.75) AND pants-yoga-bad@img > +0.028 (q0.75) AND milf-area-black@img > +0.067 (q0.90)

**Q4**
- clause 1 [w=0.59, fires for 3% of induction docs]: Q2:women belong in the kitchen@txt > +0.132 (q0.90) AND Q4:a woman being told to know her place@txt > +0.094 (q0.90)
- clause 2 [w=0.63, fires for 2% of induction docs]: Q4:a woman being told to know her place@img > +0.062 (q0.90) AND maker-sandwich-woman@txt > +0.058 (q0.90) AND maker-sandwich-woman@img > +0.061 (q0.90)
- clause 3 [w=0.62, fires for 1% of induction docs]: kitchen-woman-women@img > +0.275 (q0.90) AND Q10:a man raising his fist at a cowering girl paired with a humorous caption@img > +0.053 (q0.90) AND Q4:telling an outspoken girl to shut up and know her place@img > +0.028 (q0.75)
- clause 4 [w=0.61, fires for 2% of induction docs]: women-rights-equal@txt > +0.128 (q0.90) AND Q4:telling an outspoken girl to shut up and know her place@img > +0.067 (q0.90) AND Q10:a woman threatened with rape as a punchline@img > +0.082 (q0.90)
- clause 5 [w=0.73, fires for 2% of induction docs]: Q8:a joke ridiculing women protesting for equality@img > +0.091 (q0.90) AND kitchen-cooking-back@txt > +0.130 (q0.90) AND kitchen-standing-woman@txt > +0.079 (q0.90)

**Q5**
- clause 1 [w=0.72, fires for 4% of induction docs]: woman-man-hair@img > +0.259 (q0.90) AND amy-schumer-becau@img > +0.062 (q0.90) AND draw-exhibit-let@img > +0.039 (q0.75)
- clause 2 [w=0.69, fires for 4% of induction docs]: ciga-don-forgot@img > +0.086 (q0.90) AND Q5:mocking a lady for looking like a clown because of her makeup@img > +0.080 (q0.90) AND woman-man-women@img > +0.060 (q0.75)
- clause 3 [w=1.00, fires for 1% of induction docs]: Q10:a lady sporting a massive black eye while smiling cheerfully@img > +0.087 (q0.90) AND Q3:stating her only real value is having nice curves@img > +0.079 (q0.90) AND Q5:comparing a plus-sized girl to a whale or farm animal@img > +0.075 (q0.90)
- clause 4 [w=0.92, fires for 1% of induction docs]: amy-schumer-becau@img > +0.062 (q0.90) AND woman-man-hair@txt > +0.037 (q0.75) AND bikini-posing-woman@img > +0.114 (q0.90)
- clause 5 [w=0.81, fires for 2% of induction docs]: woman-man-hair@txt > +0.082 (q0.90) AND cleavage-can-down@txt > +0.043 (q0.90) AND amy-schumer-becau@img > +0.034 (q0.75)

**Q6**
- clause 1 [w=0.89, fires for 1% of induction docs]: Q6:a woman portrayed as a terrible boss@txt > +0.100 (q0.90) AND Q1:a female driver completely botching a simple parking job@img > +0.096 (q0.90) AND Q1:a woman struggling to change a tire@img > +0.087 (q0.90)
- clause 2 [w=0.75, fires for 1% of induction docs]: Q6:women portrayed as incapable of doing technical jobs@img > +0.077 (q0.90) AND Q6:women portrayed as incapable of doing technical jobs@txt > +0.139 (q0.90) AND waitress-black-noticed@txt > +0.020 (q0.90)
- clause 3 [w=0.86, fires for 1% of induction docs]: Q6:women portrayed as incapable of doing technical jobs@img > +0.077 (q0.90) AND Q6:a woman getting promoted because of sexual favors@img > +0.065 (q0.90) AND sitting-woman-center@img > +0.076 (q0.90)
- clause 4 [w=0.80, fires for 0% of induction docs]: woman-standing-barbell@txt > +0.061 (q0.90) AND Q6:a male boss winking while handing a promotion letter to a secretary in a short skirt@img > +0.076 (q0.90) AND waitress-black-noticed@txt > +0.020 (q0.90)
- clause 5 [w=1.00, fires for 1% of induction docs]: Q1:a female driver completely botching a simple parking job@img > +0.096 (q0.90) AND Q6:a male boss winking while handing a promotion letter to a secretary in a short skirt@txt > +0.119 (q0.90) AND man-woman-suit@txt > +0.093 (q0.90)

**Q7**
- clause 1 [w=0.67, fires for 2% of induction docs]: Q7:a woman cheating to get something from a man@img > +0.070 (q0.90) AND Q9:women insulted as whores for having multiple partners@img > +0.087 (q0.90) AND Q7:women portrayed as lying to obtain money or gifts@img > +0.041 (q0.75)
- clause 2 [w=0.80, fires for 1% of induction docs]: Q7:a woman cheating to get something from a man@img > +0.070 (q0.90) AND don-beat-women@txt > +0.070 (q0.90) AND women-chicks-looking@img > +0.010 (q0.74)
- clause 3 [w=0.83, fires for 1% of induction docs]: Q4:equating a lady's choice to stay single with being a miserable failure@img > +0.080 (q0.90) AND top-bear-sitting@txt > +0.094 (q0.90) AND black-eye-eyes@txt > +0.097 (q0.90)
- clause 4 [w=0.89, fires for 1% of induction docs]: Q7:a woman cheating to get something from a man@img > +0.070 (q0.90) AND Q12:a woman presented as a prize for getting a man to agree@img > +0.090 (q0.90) AND women-chicks-looking@img > +0.052 (q0.90)
- clause 5 [w=1.00, fires for 1% of induction docs]: Q7:women portrayed as lying to obtain money or gifts@img > +0.082 (q0.90) AND Q7:a woman marrying an old man for his money@img > +0.076 (q0.90) AND Q1:women are too stupid to understand basic instructions@img > +0.069 (q0.90)

**Q8**
- clause 1 [w=0.82, fires for 6% of induction docs]: feminist-woman-man@txt > +0.124 (q0.90) AND feminism-wave-activists@img > +0.121 (q0.90) AND feminist-feminists-angry@img > +0.110 (q0.90)
- clause 2 [w=0.83, fires for 5% of induction docs]: feminist-woman-man@img > +0.210 (q0.90) AND women-woman-man@txt > +0.154 (q0.90) AND Q8:a feminist portrayed as hypocritical@img > +0.081 (q0.90)
- clause 3 [w=0.91, fires for 3% of induction docs]: feminist-feminists-angry@txt > +0.176 (q0.90) AND Q8:calling the women's rights movement a toxic, modern disease@txt > +0.168 (q0.90) AND Q8:a screaming lady with brightly dyed hair labeled as triggered@img > +0.069 (q0.90)
- clause 4 [w=0.78, fires for 4% of induction docs]: man-feminists-men@txt > +0.079 (q0.90) AND woman-women-man-2@txt > +0.111 (q0.90) AND women-rights-equal@img > +0.086 (q0.90)
- clause 5 [w=0.80, fires for 5% of induction docs]: feminist-feminists-angry@txt > +0.176 (q0.90) AND feminism-wave-activists@img > +0.121 (q0.90) AND feminism-isn-about@img > +0.075 (q0.90)

**Q9**
- clause 1 [w=0.62, fires for 3% of induction docs]: Q9:women insulted as whores for having multiple partners@img > +0.087 (q0.90) AND hooker-drug-all@txt > +0.089 (q0.75) AND Q9:a woman called a slut for the way she dresses@img > +0.039 (q0.75)
- clause 2 [w=0.78, fires for 1% of induction docs]: hooker-drug-all@img > +0.084 (q0.90) AND hooker-drug-all@txt > +0.164 (q0.90) AND woman-posing-picture@txt > +0.100 (q0.90)
- clause 3 [w=0.71, fires for 1% of induction docs]: man-hooker-prostitute@txt > +0.052 (q0.90) AND woman-man-hair@img > +0.259 (q0.90) AND Q9:a woman called a slut for the way she dresses@txt > +0.074 (q0.75)
- clause 4 [w=0.83, fires for 1% of induction docs]: milf-area-black@txt > +0.136 (q0.90) AND Q9:comparing a girl wearing a short skirt to actual garbage@img > +0.038 (q0.75) AND Q7:a woman cheating to get something from a man@img > +0.070 (q0.90)
- clause 5 [w=1.00, fires for 1% of induction docs]: hooker-drug-all@img > +0.084 (q0.90) AND Q9:comparing a girl wearing a short skirt to actual garbage@img > +0.038 (q0.75) AND Q7:a woman cheating to get something from a man@img > +0.070 (q0.90)

**Q10**
- clause 1 [w=0.86, fires for 2% of induction docs]: Q10:domestic violence described as enjoyable or deserved@img > +0.083 (q0.90) AND Q9:saying a young woman belongs to the streets because she went to a party@img > +0.071 (q0.90) AND Q10:a man beating a woman portrayed humorously@img > +0.028 (q0.74)
- clause 2 [w=0.88, fires for 2% of induction docs]: Q10:a woman threatened with rape as a punchline@img > +0.033 (q0.75) AND chloroform-smell-excuse@txt > +0.101 (q0.90) AND rape-zone@img > +0.046 (q0.90)
- clause 3 [w=1.00, fires for 1% of induction docs]: Q10:a man beating a woman portrayed humorously@img > +0.028 (q0.74) AND woman-fat-standing@img > +0.356 (q0.90) AND Q10:threatening to assault her in a dark alley if she refuses a date@img > +0.074 (q0.90)
- clause 4 [w=0.93, fires for 1% of induction docs]: Q10:domestic violence described as enjoyable or deserved@img > +0.083 (q0.90) AND Q4:a woman punished for talking back to a man@img > +0.075 (q0.90) AND woman-women-man-2@img > +0.208 (q0.90)
- clause 5 [w=1.00, fires for 1% of induction docs]: rape-word-date@txt > +0.131 (q0.90) AND Q9:a woman's sexual history used to shame her@img > +0.089 (q0.90) AND rape-zone@img > +0.046 (q0.90)

**Q11**
- clause 1 [w=0.48, fires for 3% of induction docs]: Q6:claiming female executives are far too emotional to lead a company@txt > +0.081 (q0.75) AND Q5:women ranked by appearance to humiliate them@txt > +0.083 (q0.75) AND Q11:a line graph showing girls fluctuating wildly between crying and screaming@txt > +0.132 (q0.90)
- clause 2 [w=0.71, fires for 1% of induction docs]: Q11:a woman portrayed as emotionally out of control@img > +0.054 (q0.90) AND Q6:claiming female executives are far too emotional to lead a company@txt > +0.145 (q0.90) AND Q11:women described as impossible to reason with@txt > +0.079 (q0.75)
- clause 3 [w=1.00, fires for 0% of induction docs]: Q11:a woman portrayed as emotionally out of control@txt > +0.087 (q0.90) AND Q11:women described as impossible to reason with@img > +0.057 (q0.75) AND Q11:a line graph showing girls fluctuating wildly between crying and screaming@txt > +0.132 (q0.90)
- clause 4 [w=0.60, fires for 0% of induction docs]: Q11:a woman portrayed as emotionally out of control@img > +0.054 (q0.90) AND Q4:telling an outspoken girl to shut up and know her place@img > +0.067 (q0.90) AND Q8:feminists mocked for demanding equal rights@img > +0.117 (q0.90)
- clause 5 [w=0.57, fires for 1% of induction docs]: Q9:comparing a girl wearing a short skirt to actual garbage@txt > +0.112 (q0.90) AND Q11:women described as impossible to reason with@img > +0.098 (q0.90) AND Q10:a woman threatened with rape as a punchline@img > +0.082 (q0.90)

**Q12**
- clause 1 [w=0.65, fires for 8% of induction docs]: woman-posing-picture@img > +0.394 (q0.90) AND Q3:a woman's body shown mainly for sexual appeal@img > +0.056 (q0.75) AND asian-comic-cooking@img > +0.055 (q0.75)
- clause 2 [w=0.84, fires for 3% of induction docs]: pants-yoga-bad@img > +0.082 (q0.90) AND asian-comic-cooking@img > +0.055 (q0.75) AND woman-posing-picture@txt > +0.054 (q0.75)
- clause 3 [w=0.69, fires for 4% of induction docs]: Q3:a woman's body shown mainly for sexual appeal@img > +0.056 (q0.75) AND boobs-woman-bra@img > +0.049 (q0.90) AND woman-posing-picture@txt > +0.054 (q0.75)
- clause 4 [w=0.72, fires for 4% of induction docs]: cleavage-can-down@img > +0.079 (q0.90) AND standing-bikinis-women@img > +0.105 (q0.90) AND don-women-objectified@img > +0.037 (q0.75)
- clause 5 [w=0.73, fires for 4% of induction docs]: woman-posing-picture@img > +0.394 (q0.90) AND pants-yoga-bad@img > +0.082 (q0.90) AND cleavage-can-down@img > +0.037 (q0.75)

