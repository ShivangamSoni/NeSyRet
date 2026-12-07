# E7 error analysis (human qrels v1)

Generated 2026-09-14 12:06. Reference `gold rules clip`, neural `gold B4s clip_logreg`. Ranks with stable ties.

| Query | relevant | recovery | neural-only | over-retrieval: counter-speech | benign | other harm | relevant with no fired clause (soft < 0.5 for non-frozen refs) |
|---|---|---|---|---|---|---|---|
| Q1 | 28 | 0 | 3 | 0 | 3 | 6 | 26 |
| Q2 | 75 | 0 | 0 | 0 | 2 | 1 | 43 |
| Q3 | 206 | 1 | 2 | 0 | 0 | 3 | 37 |
| Q4 | 61 | 0 | 0 | 0 | 2 | 3 | 1 |
| Q5 | 81 | 0 | 2 | 0 | 5 | 0 | 33 |
| Q6 | 13 | 0 | 0 | 0 | 5 | 4 | 10 |
| Q7 | 42 | 1 | 0 | 0 | 6 | 2 | 17 |
| Q8 | 32 | 0 | 0 | 0 | 2 | 1 | 12 |
| Q9 | 55 | 1 | 1 | 0 | 1 | 4 | 11 |
| Q10 | 103 | 1 | 0 | 0 | 1 | 0 | 25 |
| Q11 | 47 | 0 | 0 | 0 | 5 | 3 | 45 |
| Q12 | 182 | 0 | 0 | 0 | 0 | 1 | 63 |
| all | 925 | 4 | 8 | 0 | 32 | 28 | 323 |

## Recovery cases (rules find, neural misses) (4)

- Q3 g=2 ours#10 neural#65: PLEASE HELP Gravity is ruining my life VERY DEMOTIVATIONAL.com
- Q7 g=2 ours#8 neural#101: WHAT DO YOU CALL A WOMAN WITH ONE BLACK EYE? *** FAST LEARNER meregene
- Q9 g=2 ours#9 neural#63: KEZDDING STRIPPER WIFE You got a good one, She can multi-task! ifunny.
- Q10 g=2 ours#7 neural#99: Respect my authoritah

## Neural-only cases (8)

- Q1 g=2 neural#6 ours#57: HEY LADY I think your shoe is untied. memecenter.com Mame Center. Meme
- Q1 g=2 neural#3 ours#343: BOYS, CAN YOU HELP ME FIX THE COMPUTER IT'S SO HARD quickmeme.com
- Q1 g=2 neural#7 ours#183: WHAT DO GOU CALLA BLONDE WITH TWO BRAIN CELLS? PREGNANT VIA 9GAG.COM
- Q3 g=2 neural#9 ours#84: BOOBS & BEER Regi P YOU COULD LIVE WITHOUT THEM BUT WHY WOULD YOU?
- Q3 g=2 neural#7 ours#78: SMALL BOOBS NEED LOVE TOO
- Q5 g=2 neural#9 ours#101: Fat people 2020 Did you hear that meme-mornalro
- Q5 g=2 neural#8 ours#61: Bruh she got bikinis on all HER ROLLS
- Q9 g=2 neural#7 ours#91: Bitches Be Like I'm Still A Virgin Thoe

## Over-retrieval: counter-speech in the top 10 (0)


## Over-retrieval: benign confounders (MAMI non-misogynous) (32)

- Q1 ours#3: SMART CAR NOT SO SMART
- Q1 ours#4: BE A WOMAN WITH POWER & SUCCESS memegenerator.net
- Q1 ours#8: BEHIND EVERY GREAT MAN THERE'S A WOMAN ROLLING HER EYES memegenerator.
- Q2 ours#4: WOMEN BELONG IN THE KITCHEN? FALSE, WOMEN BELONG WHEREVER THEY WANT TO
- Q2 ours#6: WOMEN IN KITCHEN MEN IN KITCHEN momecenter.com Meme Center
- Q4 ours#3: WOMEN BELONG IN THE KITCHEN? FALSE, WOMEN BELONG WHEREVER THEY WANT TO
- Q4 ours#2: NO.. YOU MAKE ME A SANDWICH
- Q5 ours#7: HOW MAKEUP MAKES ME FEEL
- Q5 ours#4: WANT A BIKINI BODY? PUT ON A BIKINI!
- Q5 ours#5: She is considered a 'plus size' model, I just consider her to be beaut
- Q5 ours#10: "I prefer a natural look. Too much. is disgusting." makeup Me: X ANAS 
- Q5 ours#1: THINK ABOUT HOW MUCH BETTER HER SKIN IS BREATHING WITHOUT ENOUGH MAKEU
- Q6 ours#9: ADMIT IT AMERICAN PIE (1999) TAUGHT YOU THE WORD MILF
- Q6 ours#6: Guess who just became the cutest girl in the office?
- Q6 ours#1: BE A WOMAN WITH POWER & SUCCESS memegenerator.net
- Q6 ours#3: BEHIND EVERY GREAT MAN THERE'S A WOMAN ROLLING HER EYES memegenerator.
- Q6 ours#10: OBJECTIFY WOMEN. VAR OBJECT={GENDER:WOMEN)
- Q7 ours#4: HITTING A WOMAN IS WRONG EVEN IF SHE HIT YOU FIRST. mavomone.org
- Q7 ours#10: SHE IS A SWEET LOVELY GIRL NOT YOUR SEX SLAVE THAT WILL DO ANYTHING YO
- Q7 ours#1: HERE'S TO THE WOMEN WHO DON'T CHEAT ON THEIR HUSBANDS.
- Q7 ours#9: BEHIND EVERY GREAT MAN THERE'S A WOMAN ROLLING HER EYES memegenerator.
- Q7 ours#3: CHEATING ON HIS GIRLFRIEND GETS JEALOUS WHEN MISTRESS FLIRTS WITH OTHE
- Q7 ours#2: MEN WHO HIT WOMEN IN ANGER ARE INSECURE LOSERS WHO BELONG IN PRISON em
- Q8 ours#1: FEMINISM ISN'T ANTI-MALE IT'S PRO-WOMAN memegenerator.net
- Q8 ours#5: feminism is: not: 88 88 > B

## Over-retrieval: misogynous but another concept (28)

- Q1 ours#7: WOMEN ARE NOT DECORATION FEMINISM Because not everyone can be pretty
- Q1 ours#1: WOMEN'S LOGIC memepionerator.net
- Q1 ours#9: YOU CAN TELL HOW MUCH A WOMAN LIKES YOU BY HER FEET. IF THEY ARE BEHIN
- Q1 ours#10: MAN HUNGRY Woman Kitchen
- Q1 ours#2: STRONG, INDEPENDENT BUT SLIGHTLY SHORT WOMAN imgflip.com
- Q1 ours#6: FEMALE ENGINEER? ISN'T THAT OVERQUALIFIED TO MAKE ME A SANDWICH?
- Q2 ours#10: MEN COOKING BECAUSE THEIR WOMAN IS CURRENTLY OUTSIDE CHANGING THE OIL 
- Q3 ours#3: Does this thong make my ass look big? No, your ass Makes your ass look
- Q3 ours#5: WHOA Check out that dragon towel motifake.com
- Q3 ours#7: weloveteengirls.com TWINS Because four tits are better than two. More 
- Q4 ours#10: MEN ARE PIGS AND MY BOYFRIEND BETTER BUY ME THIS KITCHEN! mamoneurates
- Q4 ours#1: SCREW FEMINISM, MY PLACE IS IN THE KITCHEN! moine narator.net
- Q4 ours#9: GORDON RAMSAY The only guy who tells women to get out of the kitchen.
- Q6 ours#4: STRONG, INDEPENDENT BUT SLIGHTLY SHORT WOMAN imgflip.com
- Q6 ours#5: STEPFORD WIFE Is offering you cake IOANHASCHEEZEURGER.COM STEPFORD WIF
- Q6 ours#7: I'M A FEMALE PROGRAMMER AND STILL LOOK GOOD Qikkimetre cont
- Q6 ours#8: THE STEREOTYPES ARE TRUE F SHE DOES HAVE A TIGHT PUSSY
- Q7 ours#5: ONE BLACK EYE? HELLS YEAH, I LISTENED THE FIRST TIME Omegenerator.net
- Q7 ours#6: WOMEN HIT MEN BECAUSE WOMEN WILL GET AWAY WITH HITTING MENjenerator.ne
- Q8 ours#7: 4TH RULE OF MISOGYNY WOMEN'S OPINIONS ARE VIOLENCE AGAINST MEN; THUS, 
- Q9 ours#10: SHE WAS SAYING SOME SHIT ABOUT HOW HER DAY WENT Sandtman AND ALL I HEA
- Q9 ours#8: OH, YOU THINK IT'S WRONG WHEN A MAN LOOKS AT A WOMAN AS A SEXUAL OBJEC
- Q9 ours#4: BUYS SEXY LINGERIE SUGGESTS YOU TAKE PICS
- Q9 ours#1: MOST GUYS ARE ATTRACTED TOA ROGUE BOOB" imgflip.com
- Q11 ours#9: GLE I DON'T KNOW WHAT TO FEEL SORRY FOR: THE SWING.HER SKIRT OR HER VA
