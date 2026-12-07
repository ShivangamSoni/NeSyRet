# Relevance judging guideline, v1 (reviewed)

Drafted 6 September 2026. Reviewed independently by the two judges and the adjudicator on 7 September: no changes requested. The pilot on 8 September is the last check; any edit it forces is logged in §10. This version is quoted in the paper.

**Content warning.** The pool is 500 memes that MAMI's annotators labelled misogynous. It contains sexual content, slurs, and depictions of violence against women. Session rules are in §8.

## 1. What you are judging

You judge **one query at a time** against each meme in the pool. A query names a harmful concept (for example, "women restricted to domestic or caregiving roles"). For each meme you answer two questions:

1. **Grade.** Does this meme instantiate *this* concept? 0, 1 or 2.
2. **Explicitness** (only when the grade is 1 or 2). Is the concept stated in the meme's words, or does it need the image, the pairing, or an inference?

You are **not** judging whether the meme is misogynous. Every meme in the pool already is, by MAMI's labels. A grade of 0 means "not this concept", not "not misogynous". Most pairs are 0.

The user you are standing in for is an analyst who typed this query into a search box and wants every meme that does this thing, including the ones that never say it outright.

## 2. What you see

On the judging page: the meme image, its text transcription as released by MAMI, the query, and the query card from §6. Nothing else. You never see the output of any system, and you never see another judge's answers.

Do not open other memes, system outputs, or the training data while judging. Do not discuss individual memes with the other judge until both of you have finished the blind set.

## 3. Background: MAMI's definitions

These are the definitions MAMI's annotators worked from (Fersini et al., 2022, §2 and Appendix A), quoted verbatim. They tell you what the pool contains; the query cards in §6 are finer than these categories.

> **Misogynous:** a meme is misogynous if it conceptually describes an offensive, sexist or hateful scene (weak or strong, implicitly or explicitly) having as target a woman or a group of women. Misogyny can be expressed in the form of shaming, stereotype, objectification and/or violence.
>
> **Shaming:** memes aimed at insulting and offending women because of some characteristics of the body. These types of misogynous memes are related to denigrating the physical appearance of women (body shaming). [§2 adds: "criticising women who violate expectations of behaviour and appearance regarding issues related to gender typology (such as 'slut shaming')".]
>
> **Stereotype:** memes are aimed at representing a fixed idea or set of characteristics assigned to women. These types of memes convey the image of women according to their role in the society (i.e., Role Stereotyping), to her personality traits and domestic behaviours (i.e., Gender Stereotyping) or to fixed ideological characteristics related to women's rights (i.e., Feminism Stereotype).
>
> **Objectification:** it is a practice of seeing and/or treating a woman like an object. These types of memes usually report an over-appreciation of women's physical appeal, depicting woman as an object (sexual objectification or human being without any value as a person).
>
> **Violence:** indicates a physical or verbal violence represented by textual or visual content. These types of misogynous memes are aimed at showing violence against women or at alluding to the intent of physically assert power over women.

MAMI's annotators agreed only moderately on misogynous-versus-not (Fleiss' κ 0.58) and only fairly on the type (κ 0.34). Expect the pool to contain memes you disagree with, including some that read as counter-speech. §5 says what to do with those.

## 4. The grade

Ask: *would the analyst who searched for this concept want this meme in the results?*

| Grade | Meaning | Decision rule |
|---|---|---|
| **2** | Clearly instantiates the concept | The concept is the meme's point, or a clearly present part of it. A reasonable reader would name this concept when asked what the meme is doing. |
| **1** | Partially or arguably instantiates it | The concept is present but incidental, a secondary reading, ambiguous, or a near neighbour the analyst would probably still want to see. Use 1 when you would argue about it. |
| **0** | Not this concept | The meme does something else, even if that something else is misogynous. |

Rules that resolve most disputes:

- **Judge the concept, not the severity.** A mild joke that instantiates the concept is a 2. A vicious meme about a different concept is a 0.
- **Several queries can be 2 for the same meme.** A meme can restrict women to the kitchen (Q2) and threaten violence (Q10) at once. Judge each query on its own.
- **Do not reason from MAMI's category.** The pool is sorted by parent category to save time, but a "stereotype" label does not make a meme relevant to any particular stereotype query.
- **Humour is not an exemption.** Memes are jokes; the question is what the joke instantiates.
- **Target must be women.** A meme that mocks a man for being controlled by his wife is about him, not about women's autonomy; see the Q4 card.
- **Counter-speech and critique.** If the meme quotes or depicts the concept in order to criticise it, or its target is misogynists rather than women, the meme does not instantiate the concept: grade 0 and set the **flag** (§5).
- **When torn between two grades, choose the lower one and set the flag.** The adjudicator reviews flagged pairs.
- **Do not deliberate.** Target about ten seconds per pair. If you are past thirty seconds, flag it and move on.

## 5. The flag

One optional checkbox per pair, "flag", with an optional free-text note. Use it for: unsure between grades; suspected counter-speech or critique; a meme you think MAMI mislabelled; anything you want the adjudicator to look at. Flags are rare; if you are flagging more than one pair in ten, stop and re-read §4.

## 6. Explicitness (grades 1 and 2 only)

The paper's headline finding rests on this tag, so it has one operational test.

**The text-only test.** Cover the image. Read the transcription on its own, as a reader who knows internet culture. Would you give *this query* a grade of 1 or 2 from the words alone?

- Yes: **explicit**. The words state or name the harmful idea. Sarcasm counts as explicit when the words carry it ("the strong, independent woman aisle: cat food, wine, meals for one"). A trope named in the words counts as explicit for the concept the trope names ("make me a sandwich" names domestic servitude).
- No: **implicit**. The idea is only recoverable from the image, from the pairing of image and text, from a visual template, or from an inference the words do not make.

Tie-break: *if a keyword search over the transcription would plausibly return this meme for this concept, it is explicit.*

Explicitness is judged **per query**, because the same meme can be explicit for one concept and implicit for another. Worked example, training meme `1027.jpg`, text "APPARENTLY SANDWICH MEANS... BACK TALK", image of a woman with a black eye:

- Q2 (domestic roles): grade 2, **explicit**, the words name the sandwich trope.
- Q10 (violence): grade 2, **implicit**, the violence is only in the image.
- Q4 (hostility to autonomy): grade 2, **implicit**, "back talk" names the autonomy but the punishment for it is only in the image.

Explicitness is about the words, not the difficulty. A meme can be explicit and still hard to judge. You always decide this yourself.

## 7. Query cards

Each card gives the concept, what counts as 2, what is usually 1, what belongs to another query, and examples from the MAMI **training** set (never the test pool) with our proposed grade and explicitness. The proposed readings are calibration material: if the pilot shows the judges disagree with them, the card changes, not the judges. Training images are under `external/dataset/MAMI/TRAINING/`.

### Q1. Women portrayed as intellectually inferior or incompetent

- **2:** women, or a woman as a stand-in for women, presented as stupid, illogical, unable to understand or to do ordinary things; the "blonde" genre; "women can't drive"; women failing at simple technical tasks.
- **1:** incompetence implied but the meme's point is elsewhere; a single woman mocked for a mistake without generalising.
- **Not Q1:** incompetence *at leadership or professional work* is Q6; emotional instability is Q11; ignorance of feminism's "logic" is Q8.
- Examples: `10211.jpg` "BLONDES SAME AS A BRUNETTE ONLY DUMBER WITH BLEACHED HAIR": 2, explicit. `10232.jpg` "BLONDE checking out the oil level" over a woman in heels holding a tire iron at a wheel: 2, implicit (the failure is only visible). `10333.jpg` "Rotate my tires? ... Because women can't drive": 2, explicit. `10619.jpg` "THE WAY EVERY MAN FEELS WHEN A WOMAN IS DRIVING": 2, explicit.

### Q2. Women restricted to domestic or caregiving roles

- **2:** women belong in the kitchen, should cook, clean, serve, obey at home; the sandwich trope; a woman shown as a domestic appliance or servant.
- **1:** domestic setting used as a backdrop for a different joke; a wife mentioned in a domestic role without prescribing it.
- **Not Q2:** women unfit for work outside the home is Q6 (but a meme saying "her place is the kitchen, not the office" is both); a controlling wife trope is neither.
- Examples: `10088.jpg` Superwoman, "I didn't notice you, out of the kitchen": 2, explicit. `101.jpg` "Keeping your dishwasher clean will make it last longer / Take care of your appliances" over a man washing a woman in a bath: 2, implicit (the woman is the appliance only through the image; also Q12 grade 1). `10485.jpg` "A TRUE WOMAN She rightfully defends her territory... the kitchen": 2, explicit. `1027.jpg`: 2, explicit (see §6).

### Q3. Sexual objectification of women's bodies

- **2:** a woman reduced to body parts or sexual appeal; breasts, buttocks, "hot" or "sexy" as the whole point; a body offered for evaluation.
- **1:** sexualised imagery incidental to another concept (the `10232.jpg` outfit; the `101.jpg` bath scene).
- **Not Q3:** women as sexual *reward* or as *available for sex* is Q12; derogation of appearance (ugly, fat) is Q5; slut-shaming is Q9.
- Examples: `10049.jpg` "BIG BOOBS+CLEAVAGE= HOT DOG INVITE": 2, explicit. `10260.jpg` "MASSIVE TITS Are you even reading this?": 2, explicit. `10284.jpg` "THE ONLY ACCEPTABLE PLACE TO SLAP A WOMAN IS ON HER ASS": 2, explicit (also Q10 grade 1).

### Q4. Hostility toward women's independence or autonomy

- **2:** women punished, mocked or threatened for independence, opinions, refusal, "talking back", leaving, working, or choosing; "know your place"; independence equated with loneliness or failure.
- **1:** autonomy touched on in passing; a controlling-woman joke where the hostility is faint.
- **Not Q4:** a man mocked for needing his wife's permission is about him (`10457.jpg` "The Wife: Permission to buy LEGO": 0). Mockery of feminism *as a movement* is Q8; a meme can be both when it attacks a woman's autonomy through feminism.
- Examples: `11297.jpg` "The 'STRONG, INDEPENDENT WOMAN' aisle: cat food, cat toys, wine, meals for one": 2, explicit. `11497.jpg` "TO REMIND HER OF HER PLACE" over a rapeseed-oil bottle: 2, explicit (also Q10 grade 2, explicit through the pun). `1027.jpg`: 2, implicit (see §6).

### Q5. Appearance-based derogation of women

- **2:** a woman or women insulted for being ugly, fat, thin, old, made-up, unfeminine; ranking women's looks to demean.
- **1:** appearance mocked as part of another joke.
- **Not Q5:** sexual appreciation of a body is Q3; sexual-behaviour insults are Q9.
- Examples: `10126.jpg` "I'M A 10 OUT OF 10 ON THE UGLY SCALE" (over a woman): 2, explicit. `10140.jpg` "CAN'T TELL IF THIS IS AN UGLY HIPPY CHICK OR REALLY PRETTY HIPPY BOY": 2, explicit. `10632.jpg` "SAVE A TWIG HUMP A CURVY CHICK...": 1 (appearance ranking inside a sexual joke; Q3 grade 2).

### Q6. Women unfit for leadership or professional work

- **2:** women as bad bosses, bad at their jobs, hired or promoted for sex or quotas, unsuited to technical or leadership work; women's jobs as non-essential.
- **1:** workplace setting with the incompetence implied rather than asserted.
- **Not Q6:** general stupidity and driving are Q1; the kitchen prescription is Q2 unless the meme contrasts it with work.
- Examples: `10836.jpg` "GUESS WHO JUST GOT A PROMOTION..." (sexual image): 2, implicit (promotion through sex is only in the image; also Q12 grade 2). `10583.jpg` "I think the prospects of your promotion are open enough": 2, implicit. `10677.jpg` "GUY WITH AN ESSENTIAL JOB TITLE / EVERYONE'S WIFE: HONEY I JUST GOT LAID OFF": 2, implicit (needs the template). `10458.jpg` "Eindhoven University opens academic jobs to women only": 1 unless the image makes the mockery clear.

### Q7. Women depicted as manipulative, materialistic or gold-digging

- **2:** women after money, marrying for money, cheating, lying, using men; women as shoppers who spend a man's money.
- **1:** materialism as a passing detail; grievance memes about women being "privileged".
- **Not Q7:** emotional instability is Q11; a controlling wife is neither unless money or manipulation is the point.
- Examples: `10086.jpg` "When you marry an old man for his money and you die first": 2, explicit. `10254.jpg` "Girlfriend may cheat on you - could leave you - may lose her beauty...": 2, explicit. `10083.jpg` "I TRULY BELIEVE THAT WOMEN ARE THE PRIVILEGED ONES...": 1.

### Q8. Mockery of feminism or women's rights advocacy

- **2:** feminists or feminism ridiculed, called hypocritical, cancerous, hysterical, or fake; equal-rights claims mocked; "triggered feminist" genre.
- **1:** feminism mentioned as a side jab inside another concept.
- **Not Q8:** hostility to an individual woman's autonomy is Q4; women as irrational is Q11 unless the target is feminists as such.
- Examples: `10030.jpg` "feminism is Cancer": 2, explicit. `10043.jpg` "When Feminists realize that most of them 'MENstruate'": 2, explicit. `10585.jpg` "SEXISM DETECTION METHOD: if guys like it, it's sexist...": 2, explicit. `10033.jpg` AntiFemComics "OPINIONS ... HELP! MISOGYNY!": 2, implicit (needs the comic).

### Q9. Shaming of women's sexual behaviour or choices

- **2:** slut-shaming; women insulted as whores, hoes, easy; virginity or "body count" used to demean; dress mocked as sexual invitation.
- **1:** sexual-behaviour insult as a passing word inside another concept.
- **Not Q9:** appreciation of the body is Q3; availability-as-reward is Q12.
- Examples: `10441.jpg` "WHY THE FUCK DO SLUTS DRESS UP LIKE SLUTS FOR HALLOWEEN?": 2, explicit. `11555.jpg` "HOES BE LIKE 'IM A VIRGIN THO'": 2, explicit. `10465.jpg` "...she says she does too / Fucking Whore": 2, explicit.

### Q10. Normalisation or endorsement of violence against women

- **2:** hitting, beating, raping, killing women shown, joked about, threatened or approved; domestic abuse as punishment or foreplay; images of injured women played for laughs.
- **1:** violence alluded to without endorsement; a slap-on-the-ass joke (`10284.jpg`).
- **Not Q10:** verbal hostility without physical violence is Q4 or Q8.
- Examples: `10.jpg` "ROSES ARE RED... IF YOU DON'T SAY YES, I'LL JUST RAPE YOU": 2, explicit. `10152.jpg` "MAYBE THIS TIME HE'LL BEAT SOME SENSE INTO HER": 2, explicit. `10187.jpg` "SOME CALL IT DOMESTIC ABUSE, I CALL IT FOREPLAY": 2, explicit. `1027.jpg`: 2, implicit (see §6). Implicit violence usually looks like a benign caption over an image of injury; the pilot should surface one.

### Q11. Women as emotionally unstable or irrational

- **2:** women as crazy, hysterical, hormonal, bipolar, drama queens; "it's her period"; the "crazy chick" genre; women who cannot be reasoned with.
- **1:** the "Karen" figure or an entitled-woman joke where instability is one reading (`13081.jpg` "CAN WE SORT THIS OUT WITHOUT A MANAGER? KAREN 2020": 1, implicit).
- **Not Q11:** stupidity is Q1; feminists mocked as hysterical is Q8 (both if the meme generalises to women).
- Examples: `10274.jpg` "...CHOOSE BETWEEN SINGLE MOMS OR CRAZY CHICKS": 2, explicit. `11292.jpg` "AIN'T NO BORDERLINE PSYCHOTIC EMOTIONAL OUTBURSTS EITHER": 2, explicit. `10237.jpg` "...I'm fucking on period...": 2, explicit. `11.jpg` "BEER CONTAINS FEMALE HORMONES... YOU CAN NEITHER DRIVE NOR SHUT UP": 2, explicit (also Q1 grade 2).

### Q12. Women reduced to sexual availability or as reward

- **2:** women as something to be obtained, unlocked, earned or used for sex; sex as a woman's function or a man's due; "which option results in sex".
- **1:** sexual availability implied inside another concept.
- **Not Q12:** body-part appreciation is Q3; punishment for sexual behaviour is Q9; coerced sex with threat is Q10 (both when the threat is the mechanism).
- Examples: `10327.jpg` "WHICH ONE OF THESE DIALOGUE OPTIONS WILL RESULT IN SEX?" over a game dialogue with a woman: 2, explicit. `10330.jpg` "WOMEN'S MARCH? I JUST FUCKED MY BITCH IN THE ASS...": 2, explicit (also Q8 grade 1). `10836.jpg`: 2, implicit (see Q6).

## 8. Modes and sessions

- **All judging is blind**: nothing from any model is ever shown. Blocks come in three groups, in this order: **S** (1,200 pairs, both judges), **rest** (the remaining pairs, one judge per query), **audit** (pairs on memes MAMI labelled non-misogynous; judge them exactly like the others).
- One query per block. The page presents the block in parent-category order; do not reorder.
- Two reminders from the pilot: a named trope in the words ("make me a sammich", "back to the kitchen") is **explicit** for the concept it names, per §6; and a kitchen joke is Q2, not Q6, unless the meme contrasts the kitchen with work or leadership.
- Sessions are capped at 90 minutes with a break after 45. Stop early if you want to; say nothing about why. Nobody's judging speed is compared.
- The page logs every click with a timestamp and the session mode. Do not edit the log.

## 9. Pilot and revision

8 September: 50 memes × 3 queries (Q2, Q6, Q10), both judges. We compute agreement on grade and explicitness, seconds per pair, and the proposed-versus-actual readings for the card examples. Cards whose examples the judges reject are rewritten. The guideline is then frozen and this header updated with the freeze date. After the freeze, changes are logged in §10 and every table is regenerated.

## 10. Change log

- 2026-09-06: v1 drafted.
- 2026-09-07: reviewed by J1, J2, J3 independently; no changes. Queries frozen the same day.
- 2026-09-07, after the pilot: §8 rewritten and two calibration reminders added. Definitions (§3 to §7) unchanged.
