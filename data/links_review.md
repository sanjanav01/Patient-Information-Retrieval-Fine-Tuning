# Link inventory - review sheet

For each row check: (1) the guideline text really supports the link, (2) the example question does not name the answer, (3) the generic passage is a sensible fallback and does not itself state the link. Then set `reviewed` to true in links.jsonl or tell Claude what to change.

## L01 (heldout) - snoring, unrefreshing sleep, daytime sleepiness

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]

**Question topic:** snoring, unrefreshing sleep, daytime sleepiness [sleep, G40-G47]

**Example question:** I snore a lot and wake up exhausted even after a full night. Should I get this checked?

**Gold passage:** `pcos_guideline_014` - 1.10 Obstructive Sleep Apnea

- 1.10.1: Healthcare professionals should be aware that women with PCOS have significantly higher prevalence of obstructive sleep apnea compared to women without PCOS, independent of BMI.
- 1.10.2: Women with PCOS should be assessed for symptoms of obstructive sleep apnea (i.e., snoring in combination with waking unrefreshed from sleep, daytime sleepiness or fatigue) and if present, screen with validated tools or refer for assessment.

**Generic fallback candidates:**

- `owh_heart_disease_and_stroke_heart_disease_heart_disease_risk_factors_health_conditions_011` - Heart disease risk factors you can control: Health conditions > Sleep apnea
- `owh_mental_health_good_mental_health_sleep_and_your_health_001` - Sleep and your health > How does sleep affect my mental health?
- `owh_a_z_topics_insomnia_007` - Insomnia > What are the symptoms of insomnia?

## L02 (train) - persistent low mood

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]

**Question topic:** persistent low mood [mental_health, F30-F39]

**Example question:** I have felt down and uninterested in things for weeks. Is this something to bring up with my doctor?

**Gold passage:** `pcos_guideline_019` - 2.2 Depression and Anxiety

- 2.2.1: Healthcare professionals should be aware of the high prevalence of moderate to severe depressive symptoms and depression in adults and adolescents with PCOS and should screen for depression in all adults and adolescents with PCOS, using regionally validated screening tools.
- 2.2.3: If moderate or severe depressive or anxiety symptoms are detected, practitioners should further assess, refer appropriately, or offer treatment.

**Generic fallback candidates:**

- `owh_mental_health_mental_health_conditions_postpartum_depression_002` - Postpartum depression > How do I know if I have postpartum depression?
- `owh_a_z_topics_depression_004` - Depression > What are the signs of depression?
- `owh_mental_health_mental_health_conditions_postpartum_depression_001` - Postpartum depression > What is postpartum depression?

## L03 (train) - constant worry, anxiety symptoms

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]

**Question topic:** constant worry, anxiety symptoms [mental_health, F40-F48]

**Example question:** I worry constantly and feel on edge most days. Should I be assessed for this?

**Gold passage:** `pcos_guideline_019` - 2.2 Depression and Anxiety

- 2.2.2: Healthcare professionals should be aware of the high prevalence of moderate to severe anxiety symptoms and anxiety disorders in adults and should screen for anxiety in all adults with PCOS, using regionally validated screening tools.
- 2.2.3: If moderate or severe depressive or anxiety symptoms are detected, practitioners should further assess, refer appropriately, or offer treatment.

**Generic fallback candidates:**

- `owh_mental_health_mental_health_conditions_anxiety_disorders_016` - Anxiety disorders > How do anxiety disorders affect other health conditions?
- `owh_mental_health_mental_health_conditions_anxiety_disorders_003` - Anxiety disorders > What are the major types of anxiety disorder?
- `owh_mental_health_mental_health_conditions_anxiety_disorders_001` - Anxiety disorders > What is anxiety?

## L04 (train) - whether and how often to test blood sugar

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]

**Question topic:** whether and how often to test blood sugar [endocrine_metabolic, E10-E14]

**Example question:** I am a healthy weight and in my twenties. Do I really need my blood sugar tested, and how often?

**Gold passage:** `pcos_guideline_012` - 1.9 Impaired glucose tolerance and type 2 diabetes risk

- 1.9.1: Healthcare professionals and women with PCOS should be aware that, regardless of age and BMI, women with PCOS have an increased risk of impaired fasting glucose, impaired glucose tolerance and type 2 diabetes.
- 1.9.2: Glycaemic status should be assessed at diagnosis in all adults and adolescents with PCOS.
- 1.9.3: Glycaemic status should be reassessed every one to three years, based on additional individual risk factors for diabetes.

**Generic fallback candidates:**

- `owh_a_z_topics_diabetes_012` - Diabetes > Do I need to be tested for diabetes?
- `owh_a_z_topics_diabetes_014` - Diabetes > How is diabetes treated?
- `owh_a_z_topics_diabetes_013` - Diabetes > What is prediabetes?

## L05 (train) - which blood sugar test to have

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]

**Question topic:** which blood sugar test to have [endocrine_metabolic, E10-E14]

**Example question:** My clinic offered a simple one-off blood test for sugar instead of the longer one where you drink glucose. Is the quick one good enough?

**Gold passage:** `pcos_guideline_013` - Glycaemic testing

- 1.9.9: Healthcare professionals and women with PCOS should recommend the 75-g oral glucose tolerance test (OGTT) as the most accurate test to assess glycaemic status in PCOS, regardless of BMI.
- 1.9.10: If an OGTT cannot be performed, fasting plasma glucose and/or glycated haemoglobin (HbA1c) could be considered, noting significantly reduced accuracy.

**Generic fallback candidates:**

- `owh_a_z_topics_diabetes_001` - Diabetes > What is diabetes?
- `owh_a_z_topics_diabetes_007` - Diabetes > Do women of color need to worry about diabetes?
- `owh_a_z_topics_diabetes_013` - Diabetes > What is prediabetes?

## L06 (train) - blood sugar testing before and during pregnancy

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]; Planning to try for a pregnancy in the next few months [reproductive, Z30-Z39]

**Question topic:** blood sugar testing before and during pregnancy [reproductive, O20-O29]

**Example question:** We are going to start trying for a baby soon. Are there any blood tests I should have first?

**Gold passage:** `pcos_guideline_013` - Glycaemic testing

- 1.9.11: An OGTT should be considered in all women with PCOS and without pre-existing diabetes, when planning pregnancy or seeking fertility treatment, given the high risk of hyperglycaemia and the associated comorbidities in pregnancy. If not performed preconception, an OGTT could be offered at the first prenatal visit and all women with PCOS should be offered the test at 24–28 weeks gestation.

**Generic fallback candidates:**

- `owh_mental_health_mental_health_conditions_eating_disorders_binge_eating_disorder_009` - Binge eating disorder > How does binge eating disorder affect pregnancy?
- `owh_healthy_weight_weight_fertility_and_pregnancy_005` - Weight, fertility, and pregnancy > What are the health risks for the mother of having overweight or obesity during pregnancy?
- `owh_a_z_topics_diabetes_002` - Diabetes > What are the different types of diabetes?

## L07 (train) - cholesterol testing

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]

**Question topic:** cholesterol testing [cardiovascular, E70-E90]

**Example question:** I am 26 and slim. Is there any reason for me to have my cholesterol checked?

**Gold passage:** `pcos_guideline_011` - 1.8 Cardiovascular disease risk

- 1.8.3: All women with PCOS, regardless of age and BMI, should have a lipid profile (cholesterol, low density lipoprotein cholesterol, high density lipoprotein cholesterol and triglyceride level) at diagnosis. Thereafter, frequency of measurement should be based on the presence of hyperlipidaemia and additional risk factors or global cardiovascular risk.

**Generic fallback candidates:**

- `owh_heart_disease_and_stroke_heart_disease_heart_disease_risk_factors_health_conditions_003` - Heart disease risk factors you can control: Health conditions > High cholesterol and triglycerides
- `owh_healthy_eating_how_eat_health_heart_healthy_eating_010` - Heart-healthy eating > How does cholesterol in food affect my heart?
- `owh_a_z_topics_diabetes_004` - Diabetes > Am I at risk for diabetes?  (mentions PCOS - check it does not answer the question)

## L08 (train) - how often to check blood pressure

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]

**Question topic:** how often to check blood pressure [cardiovascular, I10-I15]

**Example question:** How often should someone like me have their blood pressure measured?

**Gold passage:** `pcos_guideline_011` - 1.8 Cardiovascular disease risk

- 1.8.4: All women with PCOS should have blood pressure measured annually and when planning pregnancy or seeking fertility treatment, given the high risk of hypertensive disorders in pregnancy and the associated comorbidities.

**Generic fallback candidates:**

- `owh_heart_disease_and_stroke_heart_disease_heart_disease_risk_factors_health_conditions_001` - Heart disease risk factors you can control: Health conditions > High blood pressure
- `owh_a_z_topics_birth_control_methods_004` - Birth control methods > How can I compare the different types of birth control?
- `owh_a_z_topics_diabetes_004` - Diabetes > Am I at risk for diabetes?  (mentions PCOS - check it does not answer the question)

## L09 (train) - long-term heart disease risk

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]

**Question topic:** long-term heart disease risk [cardiovascular, I20-I25]

**Example question:** Heart disease runs in my family. Is my own risk higher than average, and should I be assessed?

**Gold passage:** `pcos_guideline_011` - 1.8 Cardiovascular disease risk

- 1.8.1: Women with PCOS should be considered at increased risk of cardiovascular disease and potentially of cardiovascular mortality, acknowledging that the overall risk of cardiovascular disease in pre-menopausal women is low.
- 1.8.2: All women with PCOS should be assessed for cardiovascular disease risk factors.

**Generic fallback candidates:**

- `owh_heart_disease_and_stroke_heart_disease_heart_attack_and_women_006` - Heart attack and women > Do women of color need to worry about heart attack risk?
- `owh_heart_disease_and_stroke_heart_disease_heart_disease_risk_factors_health_conditions_005` - Heart disease risk factors you can control: Health conditions > Overweight and obesity
- `owh_heart_disease_and_stroke_heart_disease_heart_attack_and_women_005` - Heart attack and women > How do I know if I am at risk for a heart attack?

## L10 (heldout) - risk to the womb lining from long gaps between periods

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]; No menstrual period for the past seven months, not pregnant [reproductive, N80-N98]

**Question topic:** risk to the womb lining from long gaps between periods [reproductive, N80-N98]

**Example question:** I have gone many months without a period. Is that harmful for my uterus, and do I need any screening?

**Gold passage:** `pcos_guideline_015` - 1.11 Endometrial hyperplasia and cancer

- 1.11.1: Healthcare professionals should be aware that premenopausal women with PCOS have markedly higher risk of developing endometrial hyperplasia and endometrial cancer.
- 1.11.2: Women with PCOS should be informed about the increased risk of endometrial hyperplasia and endometrial cancer, acknowledging that the overall chance of developing endometrial cancer is low, therefore routine screening is not recommended.
- 1.11.3: Long-standing untreated amenorrhea, higher weight, type 2 diabetes and persistent thickened endometrium are additional to PCOS as risk factors for endometrial hyperplasia and endometrial cancer.
- 1.11.4: Women with PCOS should be informed of preventative strategies including weight management, cycle regulation and regular progestogen therapy.

**Generic fallback candidates:**

- `owh_menstrual_cycle_period_problems_011` - Period problems > Period problem: Missing periods (amenorrhea)
- `owh_menstrual_cycle_period_problems_013` - Period problems > Period problem: Missing periods (amenorrhea) > When to call the doctor
- `owh_menstrual_cycle_period_problems_006` - Period problems > Period problem: Heavy bleeding

## L11 (heldout) - binge eating, guilt and loss of control around food

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]; Started a structured weight-loss programme three months ago [lifestyle, Z70-Z76]

**Question topic:** binge eating, guilt and loss of control around food [mental_health, F50-F59]

**Example question:** Since I started dieting I keep losing control and overeating, then feel awful about it. What should I do?

**Gold passage:** `pcos_guideline_022` - 2.5 Eating disorders

- 2.5.1: Eating disorders and disordered eating should be considered in PCOS, regardless of weight, especially in the context of weight management and lifestyle interventions (see sections 2.4 and 3.6).
- 2.5.2: If disordered eating or eating disorders are suspected, appropriately qualified practitioners should further assess via a full diagnostic interview. If an eating disorder or disordered eating is detected, appropriate management and support should be offered.

**Generic fallback candidates:**

- `owh_mental_health_mental_health_conditions_eating_disorders_binge_eating_disorder_000` - Binge eating disorder
- `owh_mental_health_mental_health_conditions_eating_disorders_binge_eating_disorder_001` - Binge eating disorder > What is binge eating disorder?
- `owh_mental_health_mental_health_conditions_eating_disorders_anorexia_nervosa_002` - Anorexia nervosa > What is the difference between anorexia and other eating disorders?

## L12 (train) - distress about appearance

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]

**Question topic:** distress about appearance [mental_health, F40-F48]

**Example question:** I have started to really dislike how my body looks and it is affecting my confidence. Is that connected to my health?

**Gold passage:** `pcos_guideline_021` - 2.4 Body Image

- 2.4.1: Healthcare professionals should be aware that features of PCOS can have a negative impact on body image.

**Generic fallback candidates:**

- `owh_mental_health_body_image_and_mental_health_body_image_000` - Body image
- `owh_mental_health_body_image_and_mental_health_body_image_001` - Body image > What is body image?
- `owh_mental_health_body_image_and_mental_health_body_image_005` - Body image > What causes a negative body image?

## L13 (train) - low sexual desire or satisfaction

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]

**Question topic:** low sexual desire or satisfaction [mental_health, F50-F59]

**Example question:** My interest in sex has dropped and it is bothering me. What could be contributing?

**Gold passage:** `pcos_guideline_020` - 2.3 Psychosexual function

- 2.3.1: Healthcare professionals could consider the multiple factors that can influence psychosexual function in PCOS including higher weight, hirsutism, mood disorders, infertility and PCOS medications.
- 2.3.2: Permission to discuss psychosexual function should be sought noting that the diagnosis of psychosexual dysfunction requires both low psychosexual function combined with related distress.

**Generic fallback candidates:**

- `owh_mental_health_good_mental_health_stress_and_your_health_006` - Stress and your health > How does stress affect women’s health?
- `owh_menopause_menopause_symptoms_and_relief_007` - Menopause symptoms and relief > Genital and urinary symptoms (GSM)
- `owh_mental_health_good_mental_health_stress_and_your_health_003` - Stress and your health > What causes stress?

## L14 (train) - choosing a treatment for depression

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]; Diagnosed with depression two months ago, not yet on treatment [mental_health, F30-F39]

**Question topic:** choosing a treatment for depression [mental_health, F30-F39]

**Example question:** My doctor mentioned starting an antidepressant. Is there anything about my situation that should affect that choice?

**Gold passage:** `pcos_guideline_028` - 2.8 Antidepressant and anxiolytic treatment

- 2.8.1: Psychological therapy could be considered first-line management, and antidepressant medications considered in adults where mental health disorders are clearly documented and persistent, or if suicidal symptoms are present, based on general population guidelines.
- 2.8.2: Lifestyle intervention and other therapies (e.g., COCP, metformin, laser hair removal) that target PCOS features should be considered, given their potential to improve psychological symptoms. Where pharmacological treatment for anxiety and depression is offered in PCOS, healthcare professionals should apply caution: to avoid inappropriate treatment with antidepressants or anxiolytics. to limit use of agents that exacerbate PCOS symptoms, including weight gain. Healthcare professionals should be aware that not managing anxiety and depression may impact adherence to PCOS treatment / management.

**Generic fallback candidates:**

- `owh_a_z_topics_depression_007` - Depression > How is depression found and treated?
- `owh_mental_health_mental_health_conditions_eating_disorders_binge_eating_disorder_008` - Binge eating disorder > How is binge eating disorder treated?
- `owh_mental_health_mental_health_conditions_postpartum_depression_008` - Postpartum depression > How is postpartum depression treated?

## L15 (train) - whether exercise helps without weight loss

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]

**Question topic:** whether exercise helps without weight loss [lifestyle, Z70-Z76]

**Example question:** I have been exercising for months but the scale has not moved. Is it still doing anything for my health?

**Gold passage:** `pcos_guideline_029` - 3.1 Effectiveness of lifestyle interventions

- 3.1.1: Lifestyle intervention (exercise alone or multicomponent diet combined with exercise and behavioural strategies) should be recommended for all women with PCOS, for improving metabolic health including central adiposity and lipid profile.
- 3.1.5: There are benefits to a healthy lifestyle even in the absence of weight loss.

**Generic fallback candidates:**

- `owh_getting_active_physical_activity_all_women_001` - Physical activity for all women > Physical activity for every woman
- `owh_heart_disease_and_stroke_heart_disease_heart_disease_prevention_001` - Heart disease prevention > Get moving
- `owh_getting_active_physical_activity_safety_000` - Stay safe during physical activity

## L16 (heldout) - gaining weight more easily than others

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]

**Question topic:** gaining weight more easily than others [endocrine_metabolic, E65-E68]

**Example question:** I seem to put on weight far more easily than my friends who eat the same way. Why might that be?

**Gold passage:** `pcos_guideline_036` - 3.5 Factors affecting weight gain in PCOS

- 3.5.2: Whilst the specific mechanisms are unclear, it is recognized that many women with PCOS will have underlying mechanisms that drive greater longitudinal weight gain and higher BMI which may: Underpin greater challenges with weight management. Highlight the importance of lifelong healthy lifestyle strategies and prevention of excess weight gain. Assist women with PCOS and healthcare professionals in forming realistic, tailored lifestyle goals.

**Generic fallback candidates:**

- `owh_healthy_weight_weight_and_obesity_002` - Weight and obesity > What causes obesity?
- `owh_healthy_weight_weight_and_obesity_003` - Weight and obesity > Does overweight and obesity affect some women more than others?
- `owh_healthy_weight_weight_fertility_and_pregnancy_003` - Weight, fertility, and pregnancy > Could reaching a healthy weight help me get pregnant?

## L17 (train) - feeling judged about weight in healthcare

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]

**Question topic:** feeling judged about weight in healthcare [lifestyle, Z70-Z76]

**Example question:** At my last appointment everything was blamed on my weight and I left feeling judged. Is that a recognised problem?

**Gold passage:** `pcos_guideline_037` - 3.6 Weight Stigma

- 3.6.1: Many women with PCOS experience weight stigma in healthcare and other settings and the negative biopsychosocial impacts of this should be recognized.
- 3.6.2: Healthcare professionals should be aware of their weight biases and the impact this has on their professional practice and on women with PCOS.

**Generic fallback candidates:**

- `owh_healthy_weight_weight_and_obesity_003` - Weight and obesity > Does overweight and obesity affect some women more than others?
- `owh_healthy_weight_weight_loss_and_women_001` - Weight loss and women > What is the best way for me to lose weight?
- `owh_healthy_weight_weight_and_obesity_011` - Weight and obesity > When should I talk to a doctor or nurse about my weight?

## L18 (train) - birth control pill for unwanted hair and irregular periods

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]

**Question topic:** birth control pill for unwanted hair and irregular periods [medications, L60-L75]

**Example question:** Could the birth control pill help with the dark hair on my chin and my unpredictable periods?

**Gold passage:** `pcos_guideline_040` - 4.2 Combined Oral Contraceptive Pills

- 4.2.1: Combined oral contraceptive pills (COCP) could be recommended in reproductive age adults with PCOS for management of hirsutism and/or irregular menstrual cycles.

**Generic fallback candidates:**

- `owh_menstrual_cycle_period_problems_005` - Period problems > Period problem: Irregular periods > When to call the doctor
- `owh_menstrual_cycle_period_problems_010` - Period problems > Period problem: Unusual (abnormal) bleeding > When to see the doctor
- `owh_a_z_topics_birth_control_methods_010` - Birth control methods > Are birth control pills safe?

## L19 (train) - metformin for someone without diabetes

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]; Body mass index 31 [endocrine_metabolic, E65-E68]

**Question topic:** metformin for someone without diabetes [medications, E10-E14]

**Example question:** I do not have diabetes, but a friend takes metformin. Would it make sense for me?

**Gold passage:** `pcos_guideline_042` - 4.3 Metformin

- 4.3.1: Metformin alone should be considered in adults with PCOS and a BMI ≥ 25 kg/m 2 for anthropometric, and metabolic outcomes including insulin resistance, glucose, and lipid profiles.

**Generic fallback candidates:**

- `owh_a_z_topics_infertility_012` - Infertility > What medicines are used to treat infertility in women?  (mentions PCOS - check it does not answer the question)
- `owh_a_z_topics_diabetes_014` - Diabetes > How is diabetes treated?
- `owh_mental_health_mental_health_conditions_anxiety_disorders_009` - Anxiety disorders > How are anxiety disorders treated?

## L20 (train) - stomach upset after starting a medicine

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]; Started metformin three weeks ago [medications, medication]

**Question topic:** stomach upset after starting a medicine [digestive, K55-K64]

**Example question:** I have had loose stools and an upset stomach for a couple of weeks. What could be causing it and will it settle?

**Gold passage:** `pcos_guideline_042` - 4.3 Metformin

- 4.3.4: Where metformin is prescribed the following need to be considered: Shared decision making needs to consider feasibility and effectiveness of active lifestyle intervention. Women should be informed that metformin and active lifestyle intervention have similar efficacy. Mild adverse effects, including gastrointestinal side-effects are generally dose dependent and self-limiting. Starting at a low dose, with 500 mg increments 1–2 weekly and extended-release preparations may minimize side effects and improve adherence. Suggested maximum daily dose is 2.5 g in adults and 2g in adolescents. Use appears safe long-term, based on use in other populations, however indications for ongoing requirement needs to be considered. Use may be associated with low vitamin B12 levels, especially in those with risk factors for low vitamin B12 (e.g., diabetes, post bariatric / metabolic surgery, pernicious anaemia, vegan diet etc.), where monitoring should be considered.

**Generic fallback candidates:**

- `owh_a_z_topics_irritable_bowel_syndrome_003` - Irritable bowel syndrome > What are the symptoms of IBS?
- `owh_a_z_topics_irritable_bowel_syndrome_001` - Irritable bowel syndrome > What is irritable bowel syndrome (IBS)?
- `owh_a_z_topics_irritable_bowel_syndrome_000` - Irritable bowel syndrome

## L21 (heldout) - trying to conceive while on a weight-loss medicine

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]; Taking semaglutide for weight management [medications, medication]

**Question topic:** trying to conceive while on a weight-loss medicine [reproductive, Z30-Z39]

**Example question:** My partner and I are thinking of trying for a baby. Is there anything about my current medicines I should sort out first?

**Gold passage:** `pcos_guideline_044` - 4.5 Anti-obesity pharmacological agents

- 4.5.2: Healthcare professionals should ensure concurrent effective contraception when pregnancy is possible for women who take GLP-1 receptor agonists, as pregnancy safety data are lacking.

**Generic fallback candidates:**

- `owh_healthy_weight_weight_fertility_and_pregnancy_003` - Weight, fertility, and pregnancy > Could reaching a healthy weight help me get pregnant?
- `owh_mental_health_mental_health_conditions_eating_disorders_anorexia_nervosa_010` - Anorexia nervosa > How does anorexia affect pregnancy?
- `owh_a_z_topics_diabetes_016` - Diabetes > Is it safe for women with diabetes to get pregnant?

## L22 (heldout) - nausea after starting a medicine

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]; Started semaglutide for weight management two weeks ago [medications, medication]

**Question topic:** nausea after starting a medicine [digestive, K20-K31]

**Example question:** I have felt nauseous most days recently. Could something I am taking be behind it?

**Gold passage:** `pcos_guideline_044` - 4.5 Anti-obesity pharmacological agents

- 4.5.3: Gradual dose escalation for GLP-1 receptor agonists is recommended to reduce gastrointestinal adverse effects.

**Generic fallback candidates:**

- `owh_a_z_topics_birth_control_methods_004` - Birth control methods > How can I compare the different types of birth control?
- `owh_mental_health_mental_health_conditions_anxiety_disorders_007` - Anxiety disorders > What are the signs and symptoms of an anxiety disorder?
- `owh_mental_health_good_mental_health_stress_and_your_health_002` - Stress and your health > What are some symptoms of stress?

## L23 (train) - contraception and pregnancy planning on an anti-androgen

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]; Taking an anti-androgen (spironolactone) for excess hair growth [medications, medication]

**Question topic:** contraception and pregnancy planning on an anti-androgen [reproductive, Z30-Z39]

**Example question:** I am thinking of stopping contraception. Does anything I take make that unsafe?

**Gold passage:** `pcos_guideline_045` - 4.6 Anti-androgen pharmacological agents

- 4.6.3: Whenever pregnancy is possible, healthcare professionals must educate and counsel women and adolescents, parents/s or guardian/s, regarding the risks of incomplete development of external genital structures of male fetuses (undervirilization) when anti-androgens are used. To prevent this, women who can get pregnant should be strongly counselled to use effective contraception (e.g., intrauterine device or COCPs).

**Generic fallback candidates:**

- `owh_a_z_topics_acne_004` - Acne > What triggers acne in women?
- `owh_mental_health_mental_health_conditions_anxiety_disorders_011` - Anxiety disorders > What types of medicine treat anxiety disorders?
- `owh_a_z_topics_birth_control_methods_009` - Birth control methods > How does birth control work?

## L24 (train) - thinning scalp hair

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]

**Question topic:** thinning scalp hair [skin_hair, L60-L75]

**Example question:** My hair is thinning along my parting and it is really upsetting me. Are there treatments?

**Gold passage:** `pcos_guideline_045` - 4.6 Anti-androgen pharmacological agents

- 4.6.2: Given the negative psychological impact of female pattern hair loss, anti-androgens in combination with COCP could be trialed, acknowledging the lack of evidence in the PCOS population.

**Generic fallback candidates:**

- `owh_a_z_topics_thyroid_disease_005` - Thyroid disease > What are the signs and symptoms of hypothyroidism?
- `owh_healthy_weight_underweight_007` - Underweight > When should I talk to a doctor or nurse about my weight?
- `owh_mental_health_mental_health_conditions_eating_disorders_anorexia_nervosa_004` - Anorexia nervosa > What are the symptoms of anorexia?

## L25 (train) - unwanted hair not improving on the pill

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]; On a combined oral contraceptive pill for eight months [medications, medication]

**Question topic:** unwanted hair not improving on the pill [skin_hair, L60-L75]

**Example question:** The hair on my face has not improved even though I have been on the pill for months. What is the next option?

**Gold passage:** `pcos_guideline_045` - 4.6 Anti-androgen pharmacological agents

- 4.6.1: In combination with effective contraception, anti-androgens could be considered to treat hirsutism in women with PCOS, if there is a suboptimal response after a minimum of six months of COCP and/or cosmetic therapy.

**Generic fallback candidates:**

- `owh_a_z_topics_acne_013` - Acne > How can I help prevent acne and acne scars?
- `owh_mental_health_mental_health_conditions_eating_disorders_anorexia_nervosa_004` - Anorexia nervosa > What are the symptoms of anorexia?
- `owh_mental_health_mental_health_conditions_anxiety_disorders_004` - Anxiety disorders > What are the major types of anxiety disorder?

## L26 (heldout) - pregnancy timing after weight-loss surgery

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]; Scheduled for weight-loss (bariatric) surgery next month [endocrine_metabolic, E65-E68]

**Question topic:** pregnancy timing after weight-loss surgery [reproductive, Z30-Z39]

**Example question:** After my operation, how soon could I get pregnant, and should I be using contraception in the meantime?

**Gold passage:** `pcos_guideline_048` - 4.9 Bariatric/ metabolic surgery

- 4.9.1: Bariatric/ metabolic surgery could be considered to improve weight loss, hypertension, diabetes (prevention and treatment), hirsutism, irregular menstrual cycles, ovulation, and pregnancy rates in women with PCOS.
- 4.9.4: Women should be strongly counselled on the likelihood of rapid return of fertility and the need to commit to effective contraception, ideally prior to surgery. Even when pregnancy is desired, contraception should be continued until a stable weight is achieved, usually after one year, to avoid significantly increased risk of growth restriction, prematurity, small for gestational age, pregnancy complications, and prolonged hospitalization of the infant.

**Generic fallback candidates:**

- `owh_healthy_weight_weight_loss_and_women_009` - Weight loss and women > What surgical options are used to treat obesity?
- `owh_healthy_weight_weight_loss_and_women_010` - Weight loss and women > Is liposuction a treatment for obesity?
- `owh_healthy_weight_weight_fertility_and_pregnancy_000` - Weight, fertility, and pregnancy

## L27 (train) - pregnancy complications to watch for

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]; Currently ten weeks pregnant [reproductive, O20-O29]

**Question topic:** pregnancy complications to watch for [reproductive, O10-O16]

**Example question:** Is my pregnancy likely to be higher risk than usual, and what should my midwife be monitoring?

**Gold passage:** `pcos_guideline_049` - 4.10 Pregnancy outcomes

- 4.10.1: Women with PCOS have higher risk pregnancies, and healthcare professionals should ensure that PCOS status is identified during antenatal care, and appropriate monitoring and support is provided.
- 4.10.2: Healthcare professionals should recognize that pregnant women with PCOS have an increased risk of: Higher gestational weight gain. Miscarriage. Gestational diabetes. Hypertension in pregnancy and preeclampsia. Intrauterine growth restriction, small for gestational age babies and low birth weight. Preterm delivery. Caesarean section.

**Generic fallback candidates:**

- `owh_healthy_weight_weight_fertility_and_pregnancy_005` - Weight, fertility, and pregnancy > What are the health risks for the mother of having overweight or obesity during pregnancy?
- `owh_mental_health_mental_health_conditions_eating_disorders_binge_eating_disorder_009` - Binge eating disorder > How does binge eating disorder affect pregnancy?
- `owh_mental_health_good_mental_health_stress_and_your_health_009` - Stress and your health > How does stress affect pregnancy?

## L28 (train) - preparing health before trying to conceive

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]; Planning to try for a pregnancy next year [reproductive, Z30-Z39]

**Question topic:** preparing health before trying to conceive [reproductive, Z30-Z39]

**Example question:** What should I get in order with my health before we start trying for a baby?

**Gold passage:** `pcos_guideline_052` - 5.1 Preconception risk factors

- 5.1.2: Consistent with routine preconception care, in women with PCOS planning pregnancy, weight, blood pressure, smoking, alcohol, diet and nutritional status, folate supplementation (higher dose in those with BMI >30 kg/m 2 ), exercise, sleep and mental, emotional and sexual health should be considered and optimized to improve reproductive and pregnancy outcomes and overall health.

**Generic fallback candidates:**

- `owh_healthy_eating_how_eat_health_vitamins_and_minerals_women_002` - Vitamins and minerals for women > What vitamins and minerals are important for women’s health? > Folic acid/folate (Vitamin B9)
- `owh_healthy_eating_healthy_eating_and_women_008` - Healthy eating and women > How do my nutritional needs change throughout life?
- `owh_healthy_eating_healthy_eating_and_women_007` - Healthy eating and women > What unique nutritional needs do women have?

## L29 (heldout) - whether symptoms continue after menopause

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]; Periods stopped two years ago (postmenopausal) [reproductive, N80-N98]

**Question topic:** whether symptoms continue after menopause [reproductive, N80-N98]

**Example question:** Now that my periods have stopped for good, will the excess hair and hormone problems go away too?

**Gold passage:** `pcos_guideline_010` - 1.7 Menopause life stage

- 1.7.1: A diagnosis of PCOS could be considered as enduring / lifelong.
- 1.7.2: Healthcare professionals could consider that both clinical and biochemical hyperandrogenism persist in the postmenopause for women with PCOS.

**Generic fallback candidates:**

- `owh_menopause_menopause_basics_002` - Menopause basics > What is perimenopause?
- `owh_a_z_topics_endometriosis_011` - Endometriosis > Does endometriosis go away after menopause?
- `owh_menopause_menopause_basics_005` - Menopause basics > What happens after menopause?

## L30 (train) - health risks for male relatives

**Record facts:** Diagnosed with polycystic ovary syndrome (PCOS) [endocrine_metabolic, E20-E35]

**Question topic:** health risks for male relatives [endocrine_metabolic, E10-E14]

**Example question:** Does my condition say anything about the health risks my brother or father might have?

**Gold passage:** `pcos_guideline_016` - 1.12 Risks in first degree relatives

- 1.12.1: Healthcare professionals could consider that fathers and brothers of women with PCOS may have an increased prevalence of metabolic syndrome, type 2 diabetes, and hypertension.

**Generic fallback candidates:**

- `owh_a_z_topics_diabetes_004` - Diabetes > Am I at risk for diabetes?  (mentions PCOS - check it does not answer the question)
- `owh_heart_disease_and_stroke_heart_disease_heart_disease_risk_factors_health_conditions_001` - Heart disease risk factors you can control: Health conditions > High blood pressure
- `owh_heart_disease_and_stroke_heart_disease_heart_attack_and_women_005` - Heart attack and women > How do I know if I am at risk for a heart attack?

## L31 (train) - unwanted coarse hair growth on face or body

**Record facts:** Menstrual cycles 40 to 60 days apart over the past year [reproductive, N80-N98]

**Question topic:** unwanted coarse hair growth on face or body [skin_hair, L60-L75]

**Example question:** I have noticed coarse dark hair growing on my chin and stomach this year. What could be behind it?

**Gold passage:** `pcos_guideline_004` - 1.3 Clinical hyperandrogenism

- 1.3.1: The presence of hirsutism alone should be considered predictive of biochemical hyperandrogenism and PCOS in adults.
- 1.3.3: A comprehensive history and physical examination should be completed for symptoms and signs of clinical hyperandrogenism, including acne, female pattern hair loss and hirsutism in adults, and severe acne and hirsutism in adolescents.

**Generic fallback candidates:**

- `owh_mental_health_mental_health_conditions_eating_disorders_anorexia_nervosa_004` - Anorexia nervosa > What are the symptoms of anorexia?
- `owh_a_z_topics_acne_013` - Acne > How can I help prevent acne and acne scars?
- `owh_menopause_menopause_basics_002` - Menopause basics > What is perimenopause?
