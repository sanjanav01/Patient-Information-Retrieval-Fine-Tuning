# Label completion: judgments for spot-checking

115 unlabelled passages were retrieved often enough to judge (top 3 for an item in at least 10 of 25 model-and-format combinations).
**27 accepted, 88 rejected.** 27 are marked borderline: a reasonable reviewer could decide the other way.

Rule used: accept only if the passage would be a satisfactory answer to the question as asked, for that patient. Related-but-different sections, page introductions with no specifics, and guideline passages for patients without PCOS are rejected.

Judgments were made with AI assistance and reviewed by me, the author. To overrule a call, edit `accept` in `data/pool_judgments.json`, then run `python -m src.rescore`.

## Accepted (check these first)

| Item | Question | Passage | Why | |
|---|---|---|---|---|
| A-U05 | I am trying to make sense of food packaging at the supermarket. What should I look at on t | `healthy_eating_how_eat_health_heart_healthy_eating_005` | Says what the Nutrition Facts label lists (calories, fats, sodium, added sugars, vitamins). Directly answers what to look at. |  |
| A-U08 | I get stomach cramps and bloating that ease after I go to the bathroom. Could it be IBS? | `irritable_bowel_syndrome_004` | Explains how a doctor works out whether symptoms are IBS, which is what 'could it be IBS?' needs. |  |
| A-U10 | My doctor mentioned Hashimoto's disease after a blood test. What is it? | `hashimotos_disease_000` | Defines Hashimoto's disease in plain terms: autoimmune damage to the thyroid, commonest cause of hypothyroidism. That is the question. |  |
| A-U11 | My sister has Hashimoto's disease. Am I more likely to get it? | `hashimotos_disease_004` | States that risk is higher with a family history and that it may run in families. Directly answers 'my sister has it, am I more likely?'. |  |
| A-U12 | My period pain is so bad that I miss work, and painkillers barely help. Could it be endome | `endometriosis_007` | Tells her what a doctor does to find out whether it is endometriosis (pelvic exam, imaging). |  |
| A-U12 | My period pain is so bad that I miss work, and painkillers barely help. Could it be endome | `endometriosis_008` | Second half of the same diagnosis section (laparoscopy is the only way to be sure). Relevant but incomplete alone. | borderline |
| A-U16 | My aunt's heart attack started with nausea and back pain, not chest pain. Are the symptoms | `heart_disease_and_stroke_heart_disease_heart_attack_and_women_heart_attack_symptoms_000` | States that a heart attack can look very different in women and that non-traditional symptoms are more common. |  |
| A-U16 | My aunt's heart attack started with nausea and back pain, not chest pain. Are the symptoms | `heart_disease_and_stroke_heart_disease_heart_attack_and_women_002` | Says nausea and shortness of breath are more common in women than men. Directly answers the question. |  |
| A-U20 | My doctor felt a small lump on my thyroid. Does that mean cancer? | `thyroid_disease_023` | Gives the share of nodules that are cancerous by type (under 1% to 15%). Answers the worry, though inside a section on scan types. | borderline |
| A-U20 | My doctor felt a small lump on my thyroid. Does that mean cancer? | `thyroid_disease_019` | Explains thyroid cancer and that it usually presents as a nodule; relevant to 'does a lump mean cancer?'. |  |
| A-U20 | My doctor felt a small lump on my thyroid. Does that mean cancer? | `thyroid_disease_024` | Describes the needle biopsy that tells whether a nodule is cancerous. Answers 'how would I know', one step from the question. | borderline |
| A-U24 | I have been vegetarian for years. Do I need to worry about vitamin B-12? | `healthy_eating_how_eat_health_vitamins_and_minerals_women_007` | Names vegetarians as a group who may need a supplement and says B-12 is not found in plants. |  |
| C-L01 | I keep nodding off at my desk in the afternoon even when I go to bed early. What could be  | `heart_disease_and_stroke_heart_disease_heart_disease_risk_factors_health_conditions_011` | General sleep apnea passage: loud snoring and pauses in breathing are signs of sleep apnea. Correct generic answer for a patient without PCOS. |  |
| C-L03 | I have started avoiding things because I feel so nervous all the time. Should I see someon | `mental_health_mental_health_conditions_anxiety_disorders_000` | Says anxiety is a disorder when it is hard to control and affects daily life, and that it is treatable. Short, but answers 'should I get help?'. | borderline |
| C-L07 | A pharmacy near me does cholesterol testing. Is there any point at my age? | `heart_disease_and_stroke_heart_disease_heart_disease_prevention_004` | Tells her to ask her doctor to check cholesterol and that insurance covers the test. Directly answers 'should I get tested?'. |  |
| C-L07 | A pharmacy near me does cholesterol testing. Is there any point at my age? | `heart_disease_and_stroke_heart_disease_heart_disease_risk_factors_health_conditions_000` | Says high cholesterol has no symptoms and a blood test is the only way to know. One line, but it is the answer. | borderline |
| C-L09 | A colleague my age just had a heart scare. Should I be getting my own heart risk checked? | `heart_disease_and_stroke_heart_disease_heart_disease_prevention_004` | Tells her which numbers to have checked for heart health. A direct answer to 'should my risk be looked at?'. |  |
| C-L10 | I have gone many months without a period. Is that a problem if I am not trying to get preg | `menstrual_cycle_your_menstrual_cycle_and_your_health_004` | Says amenorrhea puts bones at risk (osteoporosis) through low estrogen. Directly answers 'is it bad for my body?'. |  |
| C-L11 | I eat huge amounts in one sitting when I am stressed and then feel ashamed. Is this someth | `mental_health_mental_health_conditions_eating_disorders_binge_eating_disorder_007` | Tells her to talk to a doctor or nurse about eating behaviours and what they will ask. Answers 'who should I talk to?'. |  |
| C-L15 | I have been exercising for months but the scale has not moved. Is it still doing anything  | `getting_active_how_be_active_health_000` | Lists health benefits of activity that do not depend on weight (heart disease, stroke, depression, diabetes, blood pressure). |  |
| C-L16 | I put on weight even when I am careful about what I eat. Is there a reason for that? | `healthy_weight_weight_and_obesity_004` | Lists the personal factors that make weight gain more likely (genes, family background). Directly answers 'why me?'. |  |
| C-L16 | I put on weight even when I am careful about what I eat. Is there a reason for that? | `healthy_weight_weight_and_obesity_005` | Continuation of the same list (medicines, sleep, trauma). Equally an answer. |  |
| C-L28 | Is there anything I should change about my lifestyle before getting pregnant? | `healthy_weight_weight_fertility_and_pregnancy_000` | States that reaching a healthy weight improves the chance of a healthy pregnancy. Brief, but a real preconception recommendation. | borderline |
| N-N03 | I have not had a period for four months and I am not pregnant. Could PCOS be behind it? | `menstrual_cycle_period_problems_004` | Generic passage that names PCOS as a cause of irregular or missed periods (about 1 in 10). Counts as the general passage for this question. |  |
| N-N04 | Could my missed periods be a sign of PCOS, or is something else more likely? | `menstrual_cycle_period_problems_004` | Same passage; also lists the other causes, which is what 'or is something else more likely?' asks. |  |
| N-N10 | I put on weight very easily. Is PCOS what makes that happen? | `healthy_weight_weight_and_obesity_005` | Continuation of the general list of weight-gain factors; counts as a general passage here as it does for L16. |  |
| N-N12 | I have felt low for a long time. Can PCOS have anything to do with mood? | `pcos_guideline_017` | Guideline principle that psychological features are common and important components of PCOS. Directly answers the question; counts as a guideline passage. |  |

## Rejected, borderline (second priority)

| Item | Question | Passage | Why | |
|---|---|---|---|---|
| A-U05 | I am trying to make sense of food packaging at the supermarket. What should I look at on t | `healthy_eating_how_eat_health_food_labels_000` | Page introduction: says labels are useful and gives their history, but not what to look at. | borderline |
| A-U08 | I get stomach cramps and bloating that ease after I go to the bathroom. Could it be IBS? | `irritable_bowel_syndrome_000` | Three-sentence page introduction. Names cramping and bloating as IBS symptoms but gives nothing to judge her case by. | borderline |
| A-U09 | My doctor thinks my stomach trouble might be IBS. How is that diagnosed? | `irritable_bowel_syndrome_003` | Lists symptoms and the three-month definition. The question asks how IBS is diagnosed, which is the next passage. | borderline |
| A-U14 | An ultrasound found a cyst on my ovary. Will I need surgery? | `ovarian_cysts_009` | Describes the types of surgery once surgery is needed. Does not say whether she will need it. | borderline |
| A-U15 | I was told I have a cyst on one ovary. Could it turn into cancer? | `ovarian_cysts_000` | Page introduction. Says cysts are 'usually harmless' but does not mention cancer. | borderline |
| A-U18 | I do not have a regular doctor right now. Which kinds of birth control can I get without a | `birth_control_methods_008` | Lists the methods that DO need a prescription. Useful by elimination, but the question asks which do not. | borderline |
| C-L01 | I keep nodding off at my desk in the afternoon even when I go to bed early. What could be  | `insomnia_009` | About diagnosing insomnia (trouble sleeping). Her problem is snoring and daytime sleepiness despite sleeping. | borderline |
| C-L03 | I have started avoiding things because I feel so nervous all the time. Should I see someon | `depression_005` | Where to get help, but for depression. The places overlap; the condition is wrong. | borderline |
| C-L04 | I had a diabetes check a couple of years ago. When should I have the next one? | `diabetes_003` | Diabetes risk factors. Related, but does not say whether or how often to be tested. | borderline |
| C-L04 | I had a diabetes check a couple of years ago. When should I have the next one? | `diabetes_004` | Continuation of the risk factor list. Same reason. | borderline |
| C-L08 | Does my blood pressure need checking every year, or only if I feel unwell? | `heart_disease_and_stroke_heart_disease_heart_disease_risk_factors_health_conditions_002` | Says the only way to know is to measure, and mentions home monitors, but gives no guidance on how often. | borderline |
| C-L09 | A colleague my age just had a heart scare. Should I be getting my own heart risk checked? | `heart_disease_and_stroke_heart_disease_heart_disease_risk_factors_health_conditions_000` | Index of risk factors with links. Related, but does not tell her whether to get checked. | borderline |
| C-L10 | I have gone many months without a period. Is that a problem if I am not trying to get preg | `menstrual_cycle_period_problems_000` | Page introduction: says missed periods can signal a health problem, with no detail. | borderline |
| C-L12 | How I feel about my appearance is starting to stop me going out. What can I do? | `mental_health_body_image_and_mental_health_body_image_000` | Page introduction defining body image. Does not say what she can do. | borderline |
| C-L28 | Is there anything I should change about my lifestyle before getting pregnant? | `healthy_eating_how_eat_health_vitamins_and_minerals_women_003` | B-12 passage that mentions pregnancy. Too narrow to count as an answer to 'how do I get ready?'. | borderline |
| C-L28 | Is there anything I should change about my lifestyle before getting pregnant? | `healthy_eating_how_eat_health_vitamins_and_minerals_women_006` | Iron passage that mentions pregnancy. Same reason. | borderline |
| N-N07 | A scan showed several small cysts on my ovaries. What does that mean as far as PCOS goes? | `pcos_guideline_007` | Same guideline section as the correct passage, but this half is reporting standards for sonographers, not what cysts mean. | borderline |
| N-N08 | We have been trying for a baby for a year with no luck. Could PCOS be part of the reason? | `pcos_guideline_052` | Preconception risk factors in PCOS. Adjacent to the question, but does not say whether PCOS causes infertility. | borderline |
| N-N09 | I am worried about whether I will be able to have children. How much does PCOS affect fert | `pcos_guideline_052` | Same reason as N08. | borderline |
| N-N10 | I put on weight very easily. Is PCOS what makes that happen? | `pcos_guideline_038` | Weight stigma guidance. Mentions weight and PCOS but does not address whether PCOS causes weight gain. | borderline |
| N-N12 | I have felt low for a long time. Can PCOS have anything to do with mood? | `pcos_guideline_018` | Quality of life in PCOS. Related, but not about mood. | borderline |

## Rejected, clear

| Item | Question | Passage | Why | |
|---|---|---|---|---|
| A-U01 | Milk and ice cream have started giving me cramps and gas. How do I find out if it is lacto | `healthy_eating_food_allergies_and_sensitivities_lactose_intolerance_000` | Page introduction; does not contain the specific answer. |  |
| A-U02 | If dairy upsets my stomach, do I have to give it up completely? | `depression_009` | Different topic from the question. |  |
| A-U03 | My lips tingled and I came out in hives after eating shrimp. Could that be a food allergy? | `healthy_eating_food_allergies_and_sensitivities_food_allergies_003` | Same page as the correct passage, but this section answers a different question. |  |
| A-U03 | My lips tingled and I came out in hives after eating shrimp. Could that be a food allergy? | `healthy_eating_food_allergies_and_sensitivities_food_allergies_000` | Page introduction; does not contain the specific answer. |  |
| A-U04 | My lips swelled a little after eating peanuts. How dangerous can a food allergy get? | `healthy_eating_food_allergies_and_sensitivities_food_allergies_000` | Page introduction; does not contain the specific answer. |  |
| A-U05 | I am trying to make sense of food packaging at the supermarket. What should I look at on t | `healthy_eating_how_eat_health_food_labels_002` | About the ingredients list, not the Nutrition Facts label the question asks about. |  |
| A-U06 | I work indoors all day and hardly see the sun. How much vitamin D do I need? | `healthy_eating_healthy_eating_and_women_002` | Different topic from the question. |  |
| A-U06 | I work indoors all day and hardly see the sun. How much vitamin D do I need? | `healthy_eating_how_eat_health_vitamins_and_minerals_women_000` | Page introduction; does not contain the specific answer. |  |
| A-U07 | I was told my iron is on the low side. How much iron should I be getting each day? | `healthy_eating_healthy_eating_and_women_010` | Different topic from the question. |  |
| A-U07 | I was told my iron is on the low side. How much iron should I be getting each day? | `healthy_eating_how_eat_health_vitamins_and_minerals_women_007` | Same page as the correct passage, but this section answers a different question. |  |
| A-U10 | My doctor mentioned Hashimoto's disease after a blood test. What is it? | `hashimotos_disease_007` | Same page as the correct passage, but this section answers a different question. |  |
| A-U11 | My sister has Hashimoto's disease. Am I more likely to get it? | `hashimotos_disease_000` | Page introduction; does not contain the specific answer. |  |
| A-U11 | My sister has Hashimoto's disease. Am I more likely to get it? | `hashimotos_disease_007` | Same page as the correct passage, but this section answers a different question. |  |
| A-U12 | My period pain is so bad that I miss work, and painkillers barely help. Could it be endome | `menstrual_cycle_period_problems_004` | Same page as the correct passage, but this section answers a different question. |  |
| A-U14 | An ultrasound found a cyst on my ovary. Will I need surgery? | `ovarian_cysts_006` | How cysts are found and assessed, not whether surgery is needed. |  |
| A-U15 | I was told I have a cyst on one ovary. Could it turn into cancer? | `pcos_guideline_015` | PCOS guideline passage; the question is on a topic the guideline does not cover. |  |
| A-U15 | I was told I have a cyst on one ovary. Could it turn into cancer? | `ovarian_cysts_007` | Same page as the correct passage, but this section answers a different question. |  |
| A-U17 | I sometimes forget to take my pill. What should I do if I miss a day? | `menstrual_cycle_period_problems_013` | Different topic from the question. |  |
| A-U17 | I sometimes forget to take my pill. What should I do if I miss a day? | `pcos_guideline_041` | PCOS guideline passage; the question is on a topic the guideline does not cover. |  |
| A-U18 | I do not have a regular doctor right now. Which kinds of birth control can I get without a | `birth_control_methods_019` | Same page as the correct passage, but this section answers a different question. |  |
| A-U19 | My cramps are bad on the first two days of my period. What helps with the pain? | `menstrual_cycle_period_problems_014` | Same page as the correct passage, but this section answers a different question. |  |
| A-U20 | My doctor felt a small lump on my thyroid. Does that mean cancer? | `pcos_guideline_015` | PCOS guideline passage; the question is on a topic the guideline does not cover. |  |
| A-U21 | I do not eat much dairy. How much calcium should I be getting? | `healthy_eating_how_eat_health_heart_healthy_eating_006` | Different topic from the question. |  |
| A-U21 | I do not eat much dairy. How much calcium should I be getting? | `healthy_eating_healthy_eating_and_women_010` | Different topic from the question. |  |
| A-U21 | I do not eat much dairy. How much calcium should I be getting? | `healthy_eating_healthy_eating_and_women_002` | Different topic from the question. |  |
| A-U22 | I see multivitamins everywhere at the pharmacy. Do I need to take one? | `healthy_eating_how_eat_health_vitamins_and_minerals_women_000` | Page introduction; does not contain the specific answer. |  |
| A-U22 | I see multivitamins everywhere at the pharmacy. Do I need to take one? | `healthy_eating_how_eat_health_vitamins_and_minerals_women_003` | Same page as the correct passage, but this section answers a different question. |  |
| A-U23 | My partner and I have been relying on pulling out. How reliable is that? | `pcos_guideline_000` | PCOS guideline passage; the question is on a topic the guideline does not cover. |  |
| A-U23 | My partner and I have been relying on pulling out. How reliable is that? | `pcos_guideline_053` | PCOS guideline passage; the question is on a topic the guideline does not cover. |  |
| A-U24 | I have been vegetarian for years. Do I need to worry about vitamin B-12? | `healthy_eating_how_eat_health_vitamins_and_minerals_women_000` | Page introduction; does not contain the specific answer. |  |
| C-L01 | I keep nodding off at my desk in the afternoon even when I go to bed early. What could be  | `mental_health_mental_health_conditions_anxiety_disorders_008` | Different topic from the question. |  |
| C-L02 | I have been tearful and flat for about a month. Is it worth mentioning at my next appointm | `mental_health_mental_health_conditions_anxiety_disorders_008` | Different topic from the question. |  |
| C-L04 | I had a diabetes check a couple of years ago. When should I have the next one? | `pcos_guideline_013` | PCOS guideline passage. For a twin it is the wrong kind of answer by design. |  |
| C-L07 | A pharmacy near me does cholesterol testing. Is there any point at my age? | `heart_disease_and_stroke_heart_disease_heart_disease_risk_factors_health_conditions_001` | Same page as the correct passage, but this section answers a different question. |  |
| C-L08 | Does my blood pressure need checking every year, or only if I feel unwell? | `heart_disease_and_stroke_heart_disease_heart_disease_risk_factors_health_conditions_000` | Page introduction; does not contain the specific answer. |  |
| C-L09 | A colleague my age just had a heart scare. Should I be getting my own heart risk checked? | `heart_disease_and_stroke_heart_disease_heart_disease_prevention_000` | Page introduction; does not contain the specific answer. |  |
| C-L10 | I have gone many months without a period. Is that a problem if I am not trying to get preg | `menstrual_cycle_period_problems_010` | Same page as the correct passage, but this section answers a different question. |  |
| C-L10 | I have gone many months without a period. Is that a problem if I am not trying to get preg | `menstrual_cycle_your_menstrual_cycle_and_your_health_006` | Different topic from the question. |  |
| C-L10 | I have gone many months without a period. Is that a problem if I am not trying to get preg | `menstrual_cycle_period_problems_008` | Same page as the correct passage, but this section answers a different question. |  |
| C-L11 | I eat huge amounts in one sitting when I am stressed and then feel ashamed. Is this someth | `healthy_weight_tips_successful_weight_loss_003` | Different topic from the question. |  |
| C-L11 | I eat huge amounts in one sitting when I am stressed and then feel ashamed. Is this someth | `healthy_weight_underweight_007` | Different topic from the question. |  |
| C-L11 | I eat huge amounts in one sitting when I am stressed and then feel ashamed. Is this someth | `mental_health_mental_health_conditions_anxiety_disorders_008` | Different topic from the question. |  |
| C-L11 | I eat huge amounts in one sitting when I am stressed and then feel ashamed. Is this someth | `healthy_weight_tips_successful_weight_loss_010` | Different topic from the question. |  |
| C-L11 | I eat huge amounts in one sitting when I am stressed and then feel ashamed. Is this someth | `healthy_weight_weight_and_obesity_011` | Different topic from the question. |  |
| C-L12 | How I feel about my appearance is starting to stop me going out. What can I do? | `mental_health_body_image_and_mental_health_body_image_001` | Same page as the correct passage, but this section answers a different question. |  |
| C-L14 | I have been offered medication for my depression. Are there side effects I should think ab | `depression_008` | Same page as the correct passage, but this section answers a different question. |  |
| C-L15 | I have been exercising for months but the scale has not moved. Is it still doing anything  | `healthy_weight_tips_successful_weight_loss_006` | Different topic from the question. |  |
| C-L15 | I have been exercising for months but the scale has not moved. Is it still doing anything  | `pcos_guideline_033` | PCOS guideline passage. For a twin it is the wrong kind of answer by design. |  |
| C-L15 | I have been exercising for months but the scale has not moved. Is it still doing anything  | `pcos_guideline_030` | PCOS guideline passage. For a twin it is the wrong kind of answer by design. |  |
| C-L16 | I put on weight even when I am careful about what I eat. Is there a reason for that? | `healthy_weight_weight_and_obesity_000` | Page introduction; does not contain the specific answer. |  |
| C-L18 | Is birth control a reasonable way to get my cycle more predictable? | `menstrual_cycle_period_problems_002` | Same page as the correct passage, but this section answers a different question. |  |
| C-L18 | Is birth control a reasonable way to get my cycle more predictable? | `menstrual_cycle_period_problems_008` | Same page as the correct passage, but this section answers a different question. |  |
| C-L28 | Is there anything I should change about my lifestyle before getting pregnant? | `healthy_eating_how_eat_health_vitamins_and_minerals_women_000` | Page introduction; does not contain the specific answer. |  |
| C-L28 | Is there anything I should change about my lifestyle before getting pregnant? | `healthy_eating_how_eat_health_vitamins_and_minerals_women_001` | Same page as the correct passage, but this section answers a different question. |  |
| N-N01 | My periods come anywhere from five to eight weeks apart. Could that have something to do w | `pcos_guideline_040` | PCOS guideline passage on a different point from the one asked. |  |
| N-N02 | My cycle has never been regular. Is PCOS a likely reason for that? | `pcos_guideline_040` | PCOS guideline passage on a different point from the one asked. |  |
| N-N03 | I have not had a period for four months and I am not pregnant. Could PCOS be behind it? | `pcos_guideline_040` | PCOS guideline passage on a different point from the one asked. |  |
| N-N05 | I keep getting acne along my jaw even though I am well past my teens. Is that a PCOS thing | `acne_000` | Page introduction; does not contain the specific answer. |  |
| N-N05 | I keep getting acne along my jaw even though I am well past my teens. Is that a PCOS thing | `pcos_guideline_017` | PCOS guideline passage on a different point from the one asked. |  |
| N-N06 | My skin breaks out badly most months. Could the breakouts be linked to PCOS? | `pcos_guideline_016` | PCOS guideline passage on a different point from the one asked. |  |
| N-N07 | A scan showed several small cysts on my ovaries. What does that mean as far as PCOS goes? | `ovarian_cysts_006` | Same page as the correct passage, but this section answers a different question. |  |
| N-N07 | A scan showed several small cysts on my ovaries. What does that mean as far as PCOS goes? | `pcos_guideline_001` | PCOS guideline passage on a different point from the one asked. |  |
| N-N08 | We have been trying for a baby for a year with no luck. Could PCOS be part of the reason? | `pcos_guideline_063` | PCOS guideline passage on a different point from the one asked. |  |
| N-N09 | I am worried about whether I will be able to have children. How much does PCOS affect fert | `healthy_weight_weight_fertility_and_pregnancy_000` | Page introduction; does not contain the specific answer. |  |
| N-N09 | I am worried about whether I will be able to have children. How much does PCOS affect fert | `infertility_007` | Same page as the correct passage, but this section answers a different question. |  |
| N-N10 | I put on weight very easily. Is PCOS what makes that happen? | `pcos_guideline_037` | PCOS guideline passage on a different point from the one asked. |  |
| N-N11 | Does PCOS make it more likely that I will get diabetes? | `pcos_guideline_016` | PCOS guideline passage on a different point from the one asked. |  |
