# __NAME__ — paper analysis

**__TITLE__**
__AUTHORS__ (__AFFILIATIONS__)
**__VENUE__ __YEAR__**, pp. __PAGES__ ｜ DOI: __DOI__
Publication info verified __DATE__ via __SOURCE__.
<!-- No formal publication: write `preprint`, the arXiv id AND version, and "no publication
     record as of <date>, checked on <source>". Never blank, never guessed. If the archived
     copy is the arXiv version rather than the published one, say so and whether they were
     compared. An arXiv comment claiming a venue is the authors' claim, not a record. -->
Archived here: __WHICH_VERSION__ ｜ __N__ pages

Status: **__STATUS__** ｜ Last updated: __DATE__
How far it was read: <!-- required at `analysis ready` and above: sections read closely vs
skimmed, so nobody redoes the work or cites a section nobody read. -->

> Original: __URL__
> The PDF is **not committed**. Re-download: `__DOWNLOAD__`
> Extract text: `python3 extract.py` → `extracted/` (committed, greppable)
>
> **Why this paper is here**: <!-- one or two sentences: what part of the project it serves,
> and what it is evidence for. -->
>
> **Disambiguation**: <!-- only if another paper shares the name; otherwise delete. -->

---

## Conclusions

<!-- Conclusions first. One numbered point per claim, each marked **verified** (section /
     table / figure) or **inferred / not verified**. At `brief ready` every line is a
     first pass off the abstract and says so. -->

1.
2.

## Project questions

<!-- The per-paper questions from R01 §3.2, as a table, in the project's own words.
     "Not stated" is a valid answer; a value taken from another paper's table is marked
     second-hand. -->

| Question | Answer | Evidence |
|---|---|---|
|  |  |  |

---

## Method

<!-- What it actually does, in enough detail to classify it. Mark anything you constructed
     to make sense of it as [our reading], distinct from [paper text] / [paper figure]. -->

## Key numbers, with their frame

<!-- A number without its frame does not enter a comparison. Every row names the setting,
     the workload/model, the baseline AND the baseline's precision/configuration, and the
     evidence level (silicon / post-synthesis / RTL sim / simulator / analytical). Prefer
     end-to-end over peak. Derived numbers show their arithmetic and are marked inferred. -->

| Setting | Workload | Metric | Baseline | Result | Evidence level | Source |
|---|---|---|---|---|---|---|
|  |  |  |  |  |  |  |

## Is the comparison fair?

<!-- Iso-area / iso-node / iso-accuracy / iso-era / iso-training -- which hold, which do
     not, and which headline number must not be quoted. Note the escape hatch (what is kept
     at high precision) and its effect on effective cost. -->

## Cost and requirements

<!-- What it takes to use: calibration data, retraining, search time, custom hardware or
     kernels, which platform. This separates methods that ship from methods that do not. -->

## Limitations and open questions

<!-- What the paper concedes; what it does not evaluate; where our reading is uncertain. -->

## Relation to other entries

<!-- Relative links, e.g. [GPTQ](../GPTQ/ANALYSIS.md). Baselines it compares against, papers
     that criticise it or that it criticises, and conflicting numbers between entries --
     conflicts are recorded, not silently resolved. -->

## Abstract (verbatim)

> <!-- paste unedited -->
