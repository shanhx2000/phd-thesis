# previous-writings — earlier papers and the prelim, as source material

Read-only references for the dissertation: Overleaf clones of earlier work, and the prelim slides.
Cloned 2026-11-09. Each clone is its own git repo with Overleaf as the remote (token through a
repo-local `credential.helper`, as in `~/writings/papers/`). **Do not edit, commit or push here**;
content moves into the dissertation by being rewritten there (ETD guide: articles "must be
reformatted" and integrated).

| Folder | Work | Venue | Commits / last commit | Dissertation |
|---|---|---|---|---|
| `[Prelim25]Report6843354b7d9f8dbbdab6928f` | Prelim report "Efficient Inference for Quantized Deep Neural Networks" | Ph.D. Preliminary Exam, Jul 22, 2025 | 1 / 2026-04-09 | outline; Introduction, Background |
| `[ASPDAC26]Platinum68c2e0a8c3fb421dd3d6310a` | Platinum: Path-Adaptable LUT-Based Accelerator Tailored for Low-Bit Weight Matrix Multiplication (early title in the source: "B158LUT") | ASP-DAC 2026, pp. 1449–1455 | 1 / 2025-09-28 | Chapter 3 |
| `[ASPLOS27]Vortex6983714a29b15f7e120f22b9` | Vortex: Bridging Extreme Compression and Efficient LLM Inference | ASPLOS '27, pp. 1038–1053 | 66 / 2026-10-14 | Chapter 4 |
| `[GLSVLSI26]FrameSkip6a0536a0837a1b5ee877eb98` | Frame Skipping Architecture for Video-Language Model Acceleration | GLSVLSI 2026, pp. 824–829 | 1 / 2026-05-14 | not mapped (outside the quantization topic) |
| `[AISE25]NeuromorphicReview68f8e8c14156041554fc717d` | Neuromorphic Computing in the Era of Large Models (review) | Artificial Intelligence Science and Engineering 1(1), 2025 | 1 / 2026-04-30 | not mapped |
| `prelim-slides/` | prelim talk, full deck (84 slides, 31 hidden) and shared deck (46 slides, 2 hidden); local only (`.pptx` not in git) | Jul 22, 2025 | — | outline |

Venues and page numbers are from the resume's publication list (`resume/Resume 20261016/picked-publications.tex`)
and agree with the `\acmConference` lines in the Vortex and GLSVLSI sources.

## Prelim outline (slides), as used for the dissertation structure

- 2–6 Introduction: applications of neural models, challenges as models grow, benefits of quantization
- 7 Agenda — "For quantized models, how can we further improve the efficiency?"
  - (Finished) Platinum — "Exploit product sparsity with lookup tables"
  - (Ongoing) Residual Quantization Enabled Dynamic Precision — "Exploit dynamic bit sparsity"
  - (Future) Scalable LUT-based Accelerator for Mixture-of-Experts Model
- 8–23 Platinum: LUT-based computation, motivations (efficient LUT construction; ternary LUT for ternary
  weights), architecture, four-stage construction pipeline, compact weight format, system-level design,
  setup, kernel-level latency and energy
- 24–35 Residual Quantization Enabled Dynamic Precision: dynamic activation precision, residual/additive
  quantization, (de)quantization cost, LUT-DLA, architecture, preliminary results (RVQ and early exit)
- 36–39 Scalable LUT-based Accelerator for MoE: inter-chip bandwidth for activations and KV cache,
  quantized transfer, weight offloading
- 40–42 Plans, expected timeline, degree requirements
