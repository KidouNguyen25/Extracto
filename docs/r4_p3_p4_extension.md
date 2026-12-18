# R4 extension — P3 trigger quality and P4 challenging roles on OneIE

**Status:** PRE-REGISTERED DESIGN. Code and notebook are ready. No R4 run has been executed, and this file contains no R4 result.

## Question

R2/R3 showed that OneIE on WikiEvents finds entities well (test Entity F1 87.40) but finds few triggers (Trigger recall 42.17) and arguments (Role F1 32.13). See [ch04_oneie_experiments.md](../report/ch04_oneie_experiments.md). R4 asks where the argument weakness comes from, using two ideas from the comparative papers:

1. **P3 — trigger quality.** How much does OneIE's argument extraction depend on the quality of the trigger spans it learns from?
2. **P4 — challenging roles.** Does micro Role F1 hide rare roles, and does role-targeted augmentation help them?

Both questions are answered inside the sentence-level OneIE task. R4 does not reproduce P3 or P4, and its scores must not be compared with their document-level scores.

## What is taken from each paper

| Source | Idea used | Where in the paper |
|---|---|---|
| P3 (Shaar et al., TACL 13, 2025) | Four trigger sources: HUMAN, LLM, KEYWORD, RANDOM. KEYWORD uses per-event-type keyword lists. RANDOM uses a random 1–3 word span as a control. | §4.3, pp. 1564–1565 |
| P3 | WikiEvents has many events per document (15.73 in train) whose arguments lie close together (1.6 tokens). For such data, higher-quality triggers help most. | Table 1, p. 1564; Result #5, pp. 1567–1569 |
| P3 | For fine-tuned models, lower-quality triggers can often replace human ones. Pipelines suffer more from random triggers than end-to-end systems. | Result #6 and #7, p. 1569; Table 2, p. 1568 |
| P4 (Gatto et al., ACL 2025) | Challenging roles are roles with little or no training data, or semantically outlying roles. | Abstract and §1, pp. 25109–25110 |
| P4 | Mad Lib Generation: argument spans become typed blanks, and a solver fills them to create new labelled samples. | §3.1, p. 25111 |
| P4 | Role-F1 (macro over roles), 0-shot F1, and RDF1 (top 25% most outlying roles). Overall F1 can stay flat while challenging-role F1 improves. | §4.5, pp. 25114–25115; §5, pp. 25115–25116 |

## Why the design fits OneIE

The OneIE v0.4.8 scorer counts an argument as the tuple `(argument start, argument end, event type, role)`. The trigger span is not part of that tuple ([ch04_datasets_eval.md §4.4.2](../report/ch04_datasets_eval.md)). [verify_ch04.py](../scripts/verify_ch04.py) confirms this: changing only the trigger boundary leaves Role ID and Role F1 unchanged.

R4 therefore changes trigger spans **only in the training file**. Dev and test keep their gold annotation, so Role ID and Role F1 stay comparable with R2. Model selection by dev Role F1 is also independent of trigger spans. Trigger ID/Trigger F1 under KEYWORD or RANDOM only measure agreement with human triggers, and must be reported as such.

## Runs

All runs reuse the R2 setup: OneIE v0.4.8, `bert-large-cased`, `use_global_features=true`, 5 epochs, warmup 1, batch 8, beam 20, the original WikiEvents split, and `valid_patterns` computed from the unmodified train file. Only the train file changes.

| Run | Train triggers (P3) | Train augmentation (P4) | Purpose |
|---|---|---|---|
| R4-H | HUMAN | none | Rerun of R2 in the same session. Gives predictions for role-level metrics and one run-to-run difference against the recorded R2. |
| R4-K | KEYWORD | none | Cheaper, lower-quality triggers |
| R4-R | RANDOM | none | Control: triggers without lexical meaning |
| R4-A | HUMAN | Mad Lib, challenging roles | P4-style augmentation |
| R4-RA (optional) | RANDOM | Mad Lib, challenging roles | Does extra role data compensate for meaningless triggers? |

The R2/R3 timestamps show about 23 minutes per run on a Colab A100, so the four required runs take about 1.5 hours.

### Trigger conditions

Implemented in [conditions.py](../src/extracto/triggers/conditions.py):

- **HUMAN:** gold WikiEvents triggers.
- **KEYWORD:** a lexicon per event type, built from lowercased gold trigger texts in the train file. For each event, the earliest matching span in the sentence becomes the trigger. If no keyword is present, the RANDOM rule is used and counted.
- **RANDOM:** a 1–3 token span drawn inside the same sentence, seeded by `seed:sent_id:event_index`.
- In every condition, new triggers in one sentence never overlap, because OneIE tags triggers with non-overlapping BIO labels.

### Challenging-role augmentation

Implemented in [role_augmentation.py](../src/extracto/data/role_augmentation.py):

- **Challenging roles:** roles in the lower quartile of train argument counts.
- **Corpus-filled Mad Lib:** for each train sentence with a challenging-role argument, the argument mention is replaced by another train mention of the same entity type (1–5 tokens). All offsets, texts, pieces and ids are rebuilt. The default is 2 copies per sentence.
- Sentences where the target span overlaps another entity or a trigger are skipped and counted.

## Metrics

- **Official OneIE metrics** from `log.txt` at the best dev Role F1 epoch.
- **Role-level metrics** from [role_metrics.py](../src/extracto/evaluation/role_metrics.py) via [score_oneie_roles.py](../scripts/score_oneie_roles.py). Gold is rebuilt with the v0.4.8 rules: overlapping entities are remapped and only the first role per event and entity is kept.
  - per-role P/R/F1 and macro Role-F1;
  - challenging-role macro F1 (challenging plus zero-shot roles);
  - Role P/R/F1 by number of events in the sentence (`0`, `1`, `2+`), which relates to P3 Result #4/#5;
  - Role recall by token distance between gold trigger and argument (`0-2`, `3-5`, `6-10`, `11+`), which relates to the localisation argument in P3 Result #5.
- **Sanity gate:** the micro Role ID and Role numbers from `score_oneie_roles.py` must equal the logged test numbers of the same run. If they differ, the role-level metrics are not reported.

## Hypotheses and failure conditions

Record the noise level first: |R4-H − R2| test Role F1. A difference smaller than this level is **inconclusive**, because OneIE v0.4.8 does not fix a random seed and each configuration runs once.

- **H1 (P3).** P3 found mixed behaviour for end-to-end systems on WikiEvents (Table 2, p. 1568). OneIE is a joint end-to-end model, so there are two competing predictions:
  - Role F1 order HUMAN ≥ KEYWORD ≥ RANDOM, with the largest loss in sentences with `2+` events, because triggers separate events;
  - RANDOM stays within noise of HUMAN, meaning OneIE locates arguments without a meaningful trigger.

  Report which prediction the data support, or that the result is inconclusive.
- **H2 (P4).** R4-A raises challenging-role macro F1 above noise while micro Role F1 changes little. H2 fails if challenging-role macro F1 does not rise by more than the noise level.
- **H3 (optional, combined).** R4-RA recovers part of the R4-R loss. This is only meaningful if H1's first prediction holds.

## Deviations from P3 and P4

- Sentence-level OneIE graphs, not document-level templates or seq2seq models. Arguments in another sentence are already dropped by the converter.
- KEYWORD lexicons are built automatically from train gold triggers. P3 filtered its corpus-level lists by hand.
- RANDOM spans come from the event's sentence, not from the whole document.
- No LLM triggers: they need a paid API and are outside the approved scope.
- No no-trigger condition: every OneIE argument edge starts at a trigger node.
- The augmentation fills blanks from the train corpus, not with an LLM (no MLG or Struct2Text). It therefore cannot create examples for zero-shot roles. Their scores are reported separately as a known limitation.
- Challenging roles are chosen by train frequency, not by the statistical depth behind RDF1.

## Outputs

The notebook [oneie_r4_p3_p4.ipynb](../experiments/notebooks/oneie_r4_p3_p4.ipynb) writes into one series folder:

- `environment.json`: commit, GPU, package versions, scorer hash check;
- `<run>_train_stats.json`: transform statistics;
- `<run>/<timestamp>/`: `log.txt` and `result.test.json`;
- `summary/<run>/`: `metrics.json`, `error_cases.md`, `role_metrics.json`, `role_metrics.csv`;
- `summary/r4_summary.json`: comparison table, noise level and gate results.

Only aggregate statistics may be committed; the transformed train files may not. See the redistribution note in [data_manifest.json](wikievents/data_manifest.json).
