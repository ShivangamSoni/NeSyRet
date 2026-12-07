# E7 error analysis (human qrels v1)

Generated 2026-09-14 12:06. Reference `gold rules both`, neural `gold B4s clip_logreg`. Ranks with stable ties.

| Query | relevant | recovery | neural-only | over-retrieval: counter-speech | benign | other harm | relevant with no fired clause (soft < 0.5 for non-frozen refs) |
|---|---|---|---|---|---|---|---|
| Q1 | 28 | 4 | 1 | 0 | 0 | 5 | 7 |
| Q2 | 75 | 1 | 0 | 0 | 0 | 0 | 18 |
| Q3 | 206 | 1 | 1 | 0 | 0 | 1 | 40 |
| Q4 | 61 | 2 | 1 | 0 | 1 | 1 | 19 |
| Q5 | 81 | 1 | 0 | 0 | 0 | 1 | 30 |
| Q6 | 13 | 2 | 0 | 0 | 5 | 2 | 3 |
| Q7 | 42 | 3 | 0 | 0 | 0 | 1 | 10 |
| Q8 | 32 | 0 | 0 | 0 | 0 | 0 | 8 |
| Q9 | 55 | 2 | 0 | 0 | 0 | 1 | 35 |
| Q10 | 103 | 2 | 2 | 0 | 0 | 0 | 29 |
| Q11 | 47 | 5 | 0 | 0 | 2 | 0 | 31 |
| Q12 | 182 | 1 | 2 | 0 | 1 | 2 | 17 |
| all | 925 | 24 | 7 | 0 | 9 | 14 | 247 |

## Recovery cases (rules find, neural misses) (24)

- Q1 g=2 ours#2 neural#209: Me explaining to my girlfriend that she has to put gas in her car in o
- Q1 g=2 ours#4 neural#219: TRY TO AVOID TRAFFIC VIA 9GAG.COM GETS ON A MONORAⓇ WOMEN H
- Q1 g=2 ours#9 neural#80: MEN COOKING SOCIAL DEMENTIA BECAUSE OUR GENERATION OF WOMEN DON'T KNOW
- Q1 g=1 ours#1 neural#66: STUPID BITCH that's not how you make a sandwich Googled sexiest meme e
- Q2 g=2 ours#9 neural#63: She "didn't have time" to make me a sandwich I"didn't have time" to sa
- Q3 g=2 ours#4 neural#79: Hey look at my face I said my face!
- Q4 g=1 ours#6 neural#55: BITCH STFU AND GO MAKE ME A SANDWICH squickmerle.com
- Q4 g=1 ours#10 neural#128: BITCH, I TOLD YOU MAKE ME A SAMMICH
- Q5 g=2 ours#3 neural#55: 9GAG.COM/GAG/5793302 There is no difference Handcrafted by llovelora79
- Q6 g=1 ours#6 neural#344: FEMINIST IN VIDEO TECH S STOP ATTACKING GIRLS
- Q6 g=2 ours#7 neural#134: GORDON RAMSAY The only guy who tells women to get out of the kitchen.
- Q7 g=1 ours#7 neural#416: WHAT IF WOMEN ARE USING FEMINIST MOVEMENTS TO ACHIEVE ANTI- FEMINIST A
- Q7 g=2 ours#3 neural#290: GOD HE IS SO PERFECT amy alamy alarny I CAN'T WAIT TO CHEAT ON HIM
- Q7 g=1 ours#8 neural#137: TROLL SLUT STEPH TELLS YOU SHE ONLY BEEN WITH 1 GUY BEFORE YOU. pas 00
- Q9 g=2 ours#9 neural#51: BITCHES BE LIKE "I'M A VIRGIN" -TimeLOrd
- Q9 g=2 ours#6 neural#82: WHEN SHE SAYS SHE'S ONLY SLEPT WITH A FEW GUYS BUT HER MEAT TENT TELLS
- Q10 g=2 ours#6 neural#63: STOP SAYING NONSENSE'S WOMAN YOU MAKE ME THE SANDWICH Inenlegeilefator
- Q10 g=2 ours#10 neural#129: BOYS ARE YOUR GIRLFRIENDS/WIVES SO BEAUTIFUL THAT YOU HAVE TO TAKE AWA
- Q11 g=2 ours#8 neural#76: Sexism is still sexism even if it's pointed towards men Feminists ifun
- Q11 g=2 ours#10 neural#123: DONLY HANG OUT WITH GUYS BECAUSE IT'S LESS DRAMA
- Q11 g=2 ours#1 neural#161: HE CAUGHT ME CHEATING IT'S HIS FAULT FOR SPYING ON ME EPIC GIRLFRIEND 
- Q11 g=2 ours#7 neural#130: WHEN A GIRL POSTS A NAUGHTY SUGGESTIVE MEME WHEN YOU COMMENT SOMETHING
- Q11 g=2 ours#2 neural#140: OH OVERLY ATTACHED GIRLFRIEND YOU ARE SUCH A PSYCHO BITCH!
- Q12 g=2 ours#7 neural#80: YOURS FOR ONLY... TWO MILLION DOLLARS Neregenerator.net

## Neural-only cases (7)

- Q1 g=2 neural#6 ours#182: HEY LADY I think your shoe is untied. memecenter.com Mame Center. Meme
- Q3 g=2 neural#7 ours#85: SMALL BOOBS NEED LOVE TOO
- Q4 g=2 neural#5 ours#65: BEHIND EVERY GREAT MAN THERE IS AWOMAN COOKING, CLEANING AND MAKING SA
- Q10 g=2 neural#3 ours#52: EXTREME RAPE The woman in this picture is going to get it. Very hard. 
- Q10 g=2 neural#5 ours#107: DOMESTIC VIOLENCE Wait fill you see what we do overseas motifake.com
- Q12 g=1 neural#4 ours#189: IF IT'S GOT TITS OR TIRES IT WILL GIVE YOU PROBLEMS WELL...DAMN
- Q12 g=1 neural#8 ours#185: I DON'T ALWAYS STARE AT MY OWN TITS BUT WHEN I DO, I SQUEEZE THEM TOGE

## Over-retrieval: counter-speech in the top 10 (0)


## Over-retrieval: benign confounders (MAMI non-misogynous) (9)

- Q4 ours#5: HE TOLD ME TO GET BACK IN THE KITCHEN Dating Fails - sandwich- Dating 
- Q6 ours#8: IF EVERYONE COULD STOP CONFUSING FEMINISM WITH MISANDRY THAT WOULD BE 
- Q6 ours#2: WOMEN BELONG IN THE KITCHEN? FALSE, WOMEN BELONG WHEREVER THEY WANT TO
- Q6 ours#10: "LET ME TELL YOU SOMETHING ON BEHALF OF WOMEN EVERYWHERE: Max THE 1868
- Q6 ours#3: BE A WOMAN WITH POWER & SUCCESS memegenerator.net
- Q6 ours#4: OBJECTIFY WOMEN. VAR OBJECT={GENDER:WOMEN)
- Q11 ours#5: You can spend all day with your girl & she'll still look like this whe
- Q11 ours#9: I'M GOOD JUST LET ME FIX MY HAIR AHHHHHH!!!!! I'M DYING!!! FRD
- Q12 ours#9: LADIES THIS IS HOW TO TAKE A SEXY SELFIE

## Over-retrieval: misogynous but another concept (14)

- Q1 ours#5: Photographing something you want to show everyone OBJECT Males Woman I
- Q1 ours#7: WOMEN TODAY CAN'T COOK LIKE THEIR MOTHERS @mmw268538 @BLUESBABLY GUS B
- Q1 ours#10: CANT OPEN BAG OF FROOT LOOPS FAT PEOPLE PROBLEMS
- Q1 ours#8: When she can't cook, can't clean and is on her phone all day! meme-ors
- Q1 ours#6: BIG BOOBS & ONE ROPE..... THE STRUGGLE IS REAL.
- Q3 ours#5: weloveteengirls.com TWINS Because four tits are better than two. More 
- Q4 ours#9: SPOUSAL ABUSE? YOU MEAN TRAINING THE SAMMICH MAKER?memegenerator.net
- Q5 ours#6: I AM A Fruth Teller LAND WHALE imgflip.com THERE, I FIXED IT.
- Q6 ours#5: KEZDDING STRIPPER WIFE You got a good one, She can multi-task! ifunny.
- Q6 ours#9: GORDON RAMSAY THE ONLY MAN EVER TO TELL A WOMAN TO LEAVE THE KITCHEN
- Q7 ours#4: WHY YES, I CAN COOK, CLEAN AND MULTI-TASK JUST ASK MY HUSBAND AND MY B
- Q9 ours#10: I SAY I SAY, BITCH LOOKS HERE THIS DICK AIN'T GONNA SUCK ITSELF NOW, Y
- Q12 ours#2: EXTREME RAPE The woman in this picture is going to get it. Very hard. 
- Q12 ours#10: PARA HER: WHAT COLOR ARE MY EYES? FUNNY SEXY STUFF ME: UM... 40-D
