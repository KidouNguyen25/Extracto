# OneIE Error Analysis Cases

- Source run: `r2_r3_oneie_wikievents_20261213T110208Z` (Colab `NVIDIA A100-SXM4-40GB`, `MAX_EPOCH=5`, `use_global_features=true`)
- Source log: `/content/Extracto/experiments/runs/r2_r3_oneie_wikievents_20261213T110208Z/r2_baseline_global_on/20261213_110423/log.txt`
- Source predictions: `/content/Extracto/experiments/runs/r2_r3_oneie_wikievents_20261213T110208Z/r2_baseline_global_on/20261213_110423/result.test.json`
- Best epoch (by dev role F1): `2`

## Case 1: `wiki_mass_car_bombings_1_news_8-0`
- **Sentence:** The Taliban killed more than 100 members of the Afghan security forces inside a military compound in central Maidan Wardak province on Monday , a senior defense official said .
- **argument_miss** | Expected: `killed -> The Taliban (Killer)` | Predicted: `<missing: entity_not_predicted>`
- **argument_spurious** | Expected: `<none>` | Predicted: `killed -> Taliban (Killer)`
- **argument_spurious** | Expected: `<none>` | Predicted: `killed -> Maidan Wardak province (Place)`

## Case 2: `wiki_mass_car_bombings_1_news_8-1`
- **Sentence:** " We have information that 126 people have been killed in the explosion inside the military training center , eight special commandoes are among the dead , " said a senior official in the defense ministry in Kabul , speaking on condition of anonymity .
- **trigger_miss** | Expected: `explosion (Conflict.Attack.DetonateExplode)` | Predicted: `<missing>`
- **argument_miss** | Expected: `explosion -> training center (Place)` | Predicted: `<missing: trigger_not_predicted>`

## Case 3: `wiki_mass_car_bombings_1_news_8-2`
- **Sentence:** The official said the assault began on Monday morning when the attackers rammed a car full explosives through a military checkpoint and detonated the vehicle inside the campus of the National Directorate of Security ( NDS ) forces training center in Maidan Shahr , the capital of Maidan Wardak province .
- **trigger_miss** | Expected: `the assault (Conflict.Attack.DetonateExplode)` | Predicted: `<missing>`
- **argument_miss** | Expected: `detonated -> campus (Target)` | Predicted: `<missing: link_missed>`
- **argument_spurious** | Expected: `<none>` | Predicted: `detonated -> attackers (Attacker)`
- **argument_spurious** | Expected: `<none>` | Predicted: `detonated -> checkpoint (Target)`

## Case 4: `wiki_mass_car_bombings_1_news_8-3`
- **Sentence:** Two gunmen entered the campus right after the explosion and shot at many Afghan soldiers before being gunned down during the clashes .
- **trigger_mismatch** | Expected: `shot (Conflict.Attack.DetonateExplode)` | Predicted: `shot (Conflict.Attack.Unspecified)`
- **trigger_spurious** | Expected: `<none>` | Predicted: `gunned (Life.Die.Unspecified)`
- **argument_miss** | Expected: `shot -> campus (Place)` | Predicted: `<missing: link_missed>`
- **argument_spurious** | Expected: `<none>` | Predicted: `gunned -> gunmen (Killer)`
- **argument_spurious** | Expected: `<none>` | Predicted: `gunned -> campus (Place)`
- **argument_spurious** | Expected: `<none>` | Predicted: `gunned -> soldiers (Victim)`

## Case 5: `wiki_mass_car_bombings_1_news_8-4`
- **Sentence:** Defense ministry officials said the Taliban had used U . S . - made armored Humvee vehicles captured from Afghan forces as a car bomb in order to breach the military fortifications .
- **trigger_spurious** | Expected: `<none>` | Predicted: `breach (ArtifactExistence.DamageDestroyDisableDismantle.Unspecified)`
- **argument_spurious** | Expected: `<none>` | Predicted: `breach -> Humvee (Instrument)`
- **argument_spurious** | Expected: `<none>` | Predicted: `breach -> vehicles (Instrument)`
- **argument_spurious** | Expected: `<none>` | Predicted: `breach -> car (Instrument)`
- **argument_spurious** | Expected: `<none>` | Predicted: `breach -> bomb (Instrument)`

## Case 6: `wiki_mass_car_bombings_1_news_8-5`
- **Sentence:** A second source residing in Maidan Wardak province said more than 100 members of National Directorate of Security ( NDS ) were killed in the complex attack .
- **trigger_miss** | Expected: `attack (Conflict.Attack.DetonateExplode)` | Predicted: `<missing>`
- **argument_miss** | Expected: `killed -> complex (Place)` | Predicted: `<missing: link_missed>`
- **argument_miss** | Expected: `attack -> complex (Place)` | Predicted: `<missing: trigger_not_predicted>`
- **argument_miss** | Expected: `attack -> members (Target)` | Predicted: `<missing: trigger_not_predicted>`

## Case 7: `wiki_mass_car_bombings_1_news_8-6`
- **Sentence:** " I have been in touch with the NDS official in the province and they told me that over 100 members of the NDS were killed in the big explosion , " the former provincial official said .
- **trigger_miss** | Expected: `been in touch (Contact.Contact.Correspondence)` | Predicted: `<missing>`
- **argument_miss** | Expected: `been in touch -> I (Participant)` | Predicted: `<missing: trigger_not_predicted>`
- **argument_miss** | Expected: `been in touch -> official (Participant)` | Predicted: `<missing: trigger_not_predicted>`

## Case 8: `wiki_mass_car_bombings_1_news_8-7`
- **Sentence:** Sharif Hotak , a member of the provincial council in Maidan Wardak said he saw bodies of 35 Afghan forces in the hospital .
- **trigger_miss** | Expected: `saw (Cognitive.IdentifyCategorize.Unspecified)` | Predicted: `<missing>`
- **argument_miss** | Expected: `saw -> bodies (IdentifiedObject)` | Predicted: `<missing: trigger_not_predicted>`
- **argument_miss** | Expected: `saw -> he (Identifier)` | Predicted: `<missing: trigger_not_predicted>`

## Case 9: `wiki_mass_car_bombings_1_news_8-8`
- **Sentence:** " Many more were killed . Several bodies were transported to Kabul city and many injured were transferred to hospitals in Kabul , " said Hotak , adding that " the government was hiding the accurate casualty figures to prevent a further dip in the morale of the Afghan forces . "
- **trigger_miss** | Expected: `transferred (Movement.Transportation.Unspecified)` | Predicted: `<missing>`
- **trigger_spurious** | Expected: `<none>` | Predicted: `killed (Life.Die.Unspecified)`
- **argument_miss** | Expected: `transported -> Kabul city (Destination)` | Predicted: `<missing: entity_not_predicted>`
- **argument_miss** | Expected: `transferred -> hospitals (Destination)` | Predicted: `<missing: trigger_not_predicted>`
- **argument_miss** | Expected: `transferred -> injured (PassengerArtifact)` | Predicted: `<missing: trigger_not_predicted>`
- **argument_spurious** | Expected: `<none>` | Predicted: `killed -> more (Victim)`
- **argument_spurious** | Expected: `<none>` | Predicted: `transported -> hospitals (Destination)`
- **argument_spurious** | Expected: `<none>` | Predicted: `transported -> forces (Transporter)`

## Case 10: `wiki_mass_car_bombings_1_news_8-9`
- **Sentence:** " The explosion was very powerful . The whole building has collapsed , " he said .
- **trigger_spurious** | Expected: `<none>` | Predicted: `collapsed (ArtifactExistence.DamageDestroyDisableDismantle.Destroy)`
- **argument_spurious** | Expected: `<none>` | Predicted: `collapsed -> building (Artifact)`
