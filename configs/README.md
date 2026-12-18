# Configs

Version-controlled, non-sensitive records of experiment settings.

- `oneie_wikievents_r2_r3.json`: the executed R2/R3 series: OneIE release, hardware, dataset counts after the length filter, shared hyperparameters and Colab log folders.
- `oneie_wikievents_r4.json`: the pre-registered R4 series. The R4 notebook reads its run list and transform settings from this file.

Every run must reference its exact configuration revision and seed. Do not commit tokens, passwords or restricted dataset paths containing sensitive information.
