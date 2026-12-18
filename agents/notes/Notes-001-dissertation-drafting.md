# Dissertation drafting session · 2026-12-15

**Current title** — *Hardware Accelerator Design for Efficient Inference of Deep Neural Networks*. This supersedes the [abbreviated title](../reports/Reports-005-title.md).

## Author decision · 2026-12-15

Keep quantized models as the primary focus. Weight quantization motivates the two lookup-table accelerators, Platinum and Vortex. Mixed-precision support motivates Reconfigurable Operator Auto-Generation (ROG). FrameSkip extends the scope to video-language models.

**Applied locally.** [Research chapter revision](../reports/Reports-006-research-chapters.md) and the organization section in Chapter 1. The current order is Introduction → Background → Platinum → Vortex → ROG → FrameSkip → Conclusion. The wafer-scale source remains available with its inclusion commented out. Chapter 5 uses a worked arithmetic example. Its reported area savings apply to the benchmark suite. Chapter 6 distinguishes fixed-threshold accuracy from simulated efficiency with dataset-specific thresholds.

## Where to work

- [Manuscript entry point](../../dissertation/Dissertation6aecdcd7c2d285066b6e7d2f/dissertation.tex) sets the title, chapter order and bibliography. This Overleaf project has its own Git history. At session start, `git status -sb` showed `## main...origin/main [ahead 4]` and local edits to the entry point, Background, the bibliography, Platinum and Vortex. Remote state was not checked.
- [Previous writings](../../previous-writings/README.md) indexes the prelim report, slides and earlier papers. The sibling `../papers/` relative to the thesis root also has active paper projects. Use the chapter source comments to identify the intended copy.
- [Advisor discussion deck](../../defense/prep/README.md) groups work by operator design, architecture and communication. Its order differs from the manuscript. The later author decision above takes precedence.
- [Project guide](../instructions/R01-REPO-GUIDE.md) covers manuscript review and source ownership. [Build instructions](../../README.md#build-the-dissertation) cover compilation and format checks. Official documents live under `logistics/guidelines/`, with scheduling tracked in [TIMELINE.md](../../TIMELINE.md).

## Verified chapter map before the scope decision

| Chapter | Local contents |
|---|---|
| 1 · Introduction | Outline from motivation through contributions, collaboration and organization. The prelim question is “For quantized models, how can we further improve the efficiency?” |
| 2 · [Background](../../dissertation/Dissertation6aecdcd7c2d285066b6e7d2f/Background/background.tex) | Model growth → deployment challenges → analytical and non-analytical quantization → product, transitive and contextual sparsity. Introduce mixture-of-experts models before vision-language models. Keep diffusion brief. |
| 3 · Platinum and 5 · Vortex | Each chapter includes sections from its own `paper/tex/`. The author identifies both background sections as sources for Chapter 2. |
| 4 · Mixture-of-experts inference on wafer-scale chips and 6 · Reconfigurable operators | Candidate chapters with titles and labels only. |
| 7 · Conclusion | Headings for contributions and future directions. |

## Proposed opening for Chapter 2

A model’s parameter count tells us how many weights it contains. How much memory those weights occupy depends on how we represent them. How quickly the model runs depends in part on what the hardware can do with that representation.

Consider a matrix multiplication in which each weight takes one of four values. For a given input activation, there are at most four distinct products with those weights. An accelerator could compute the products once and look them up wherever the corresponding weights occur. Whether this saves time depends on how often the products are reused and how much it costs to build and access the table.

**Inferred drafting direction.** Use this example to connect model growth to the research question, then return to it in Section 2.4. The example assumes a shared set of weight values. Explain how separate scaling groups limit reuse when introducing quantization. This is a draft for discussion, outside the manuscript.

## December 17 · Defense revisions

**Author instructions.** Keep quantized models central to the presentation. Use *Hardware Accelerator Design for Efficient Inference of Quantized Deep Neural Networks* on the slides. The manuscript retains its December 15 title. Give Focus a brief place among other doctoral work.

**Verified sources and implementation.** The [current slide map](../../defense/prep/README.md) links all three page guides. The revised outline has 42 slides and the complete talk has 52. Both turn from weight storage and arithmetic area to the repeated 1011 pattern from the author's [survey section](../../../../moe_ws/quantization_survey/latex-draft/sections/stage3/s3-1-into-the-table.tex). The activations 2, 3, 5 and 7 are an illustrative choice. The three highlighted columns select 2 + 5 + 7 = 14. The next slide uses the survey’s figures/lut-gemm.pdf. The local FrameSkip paper's background and evaluation distinguish vector-level reuse in Focus from frame selection and document the simulator extension. Focus occupies outline slide 41 and complete slide 51.

**Editing process.** Each file under defense/slides-outline shares the corresponding presentation stem. Treat these files as working documents. Preserve user entries under Author instructions. Update the associated page by title when reordering slides. The generator only writes PowerPoint files. Captions in Markdown are short speaking suggestions, independent of the more detailed speaker notes. The November deck remains unchanged.

## December 15 presentations · historical build

The author requested an updated outline followed by a complete defense deck and authorized reusable scripts in the agents directory. [Deck index and slide map](../../defense/prep/README.md). The November deck remains intact.

**Source choices.** Use v2-vq.pptx for Vortex. The earlier outline supplies the Platinum evaluation and operator-design charts. Preserve the chart workbook filenames because the chart relationships reference them directly. Some grouped equations in the earlier deck overlap when rendered by LibreOffice. The generator uses the Platinum and FrameSkip paper figures for these diagrams. The 50-slide version expands the operator example, benchmark methods, ablations and frame-selection trade-offs. The 25-slide outline ends with advisor discussion questions.

**Verified locally.** Both decks have notes on each slide. The generator uses the source presentations’ notes for retained technical slides and new notes for the narrative and adapted figures. The package checker validates internal relationships, including the embedded chart data, and checks chapter headings in the LibreOffice previews. Visual review used rendered previews. Microsoft PowerPoint playback and talk duration remain untested.

### Rebuilding the presentations

From the thesis root, use Python with python-pptx 1.0.2, XlsxWriter and PyMuPDF, plus LibreOffice. Generate into a fresh directory so manual edits to the December decks survive. The slide numbers in the generator are one-based. The source decks and paper files must remain available locally.

```bash
out=$(mktemp -d)
python3 agents/scripts/build_defense.py --out "$out"
libreoffice -env:UserInstallation="file://$out/office" --headless --convert-to pdf --outdir "$out" "$out"/*.pptx
python3 agents/scripts/check_defense.py "$out"/*.pptx
```

[Generator](../scripts/build_defense.py) · [Checker](../scripts/check_defense.py)

## Manuscript verification

The December build produced 87 pages. Title capitalization passed. The report flagged the right margin on page 31 of the file, draft links and bookmarks, empty headings, and fonts outside the template set. No unresolved citations or cross-references appeared in the final build log. The mixed-precision case study remains illustrative. See the [attribution checklist](../todo/TODO-003-chapter-attribution.md).

## December 17 · What quantization provides

**Author request.** Open with the preliminary exam’s discussion of benefits, using the 16-to-8-bit comparison. Compare model footprints in GPU capacity tiers, then present core areas obtained on cmp00. The [outline](../../defense/slides-outline/Haoxuan_261215-Dissertation_Outline.md) and [complete guide](../../defense/slides-outline/Haoxuan_261215-Dissertation_Complete.md) record generation steps and captions on slides 2–4.

**Verified.** The [synthesis script](../scripts/defense_mac.sh) makes a new working copy of the survey flow on cmp00. The remote and local generator and golden model matched before adding INT18. Include src/file_list.f even though it contains comments only. The first attempt lacked that file and stopped at HDL loading. The successful run is defense_mac_kCScgg8y. Both register-transfer-level simulations passed 4,001 cycles each with no mismatches. The [results](../reports/figures/defense_mac.csv) agree with both area reports. At a 2 ns target the FP16 and INT8/INT18 cores have 0 and 232 ps slack respectively.

**Derived.** INT8/INT18 occupies 224.406 ÷ 1715.364 × 100 = 13.08% of the FP16 core area. This compares two individual synthesized units. It does not measure the area of the reconfigurable operator in Chapter 5. The memory figure uses model tensor counts and nominal capacities. No model weights were downloaded.

## December 17 · Duke template and technical sequence

The author selected C7.Platinum, C1.Vortex-tmp, the November ROG overview and v2-vq in PowerPoint and PDF. The generator retains the v2-vq master and uses the matching 2666 × 1499 background from the PDF to avoid decoding a 144-megapixel image during export. Set explicit title and subtitle widths on the campus layout to prevent clipping. Leave uploads and the November deck unchanged.

The survey example now leads straight into Platinum. Explain the redundant bit planes before discussing online shortcuts and the offline schedule. Compare binary and ternary updates above the four horizontal stages. Use the fixed ternary codebook to introduce Vortex’s learned codebooks. Keep SPU and QAU out of the dense architecture view. Introduce them separately through KV quantization and per-codebook thresholding. The reconstruction-loss example uses positive scalar terms and is illustrative. The FP16 and dual INT8 multiplier merge is also illustrative. ROBench-21 provides the measured ROG comparison. FrameSkip takes two pages, followed by one Focus page and a title-only Future work page.

The Platinum pie labels 0.954 mm² and the paper table reports 0.955 mm². Retain the original pie pending reconciliation. The configuration at cmp00 in ~/b158lut_hw/b158lut_ws/rtl/b158lut_config.svh gives two reads across eight columns. The slide reports output lanes. Some accumulator RTL drives four columns, so an independent physical accumulator count needs confirmation.

Rebuilt both PowerPoints and exported with LibreOffice. Checked master rendering, cover placement, technical examples and the page sequence. The checker validates package references, shape IDs, speaker notes, PDF content, final blank body and guide entries. All 123 page headings across three guides matched their decks. Native PowerPoint playback remains untested.

## December 18 · GPU memory and checkpoint precision

Replaced the tier chart on page 3 in both December decks with one editable dot plot. Six rows follow increasing 16-bit checkpoint size. The logarithmic axis spans the three AQLM examples through DeepSeek. Dashed lines retain the 24, 32, 48, 80 and 640 GB capacities. The [preview](../reports/figures/defense_weights.png) and [16 source records](../reports/figures/defense_weights.csv) accompany the two updated page guides. Use memory_plot() in the generator.

The chart uses serialized checkpoint sizes, including mixed-precision tensors and codebooks, assuming full GPU residency. The nominal Qwen4 model name excludes substantial embedding storage, so it follows Mixtral. DeepSeek’s native checkpoint mixes FP4 and FP8. Its BF16 comparison comes from Unsloth. Hugging Face download totals cannot rank individual files in a multi-format repository. Only metadata was retrieved. Both exported page 3 images matched, and the guide, package and PDF checks passed.

### December 18 · Revised model selection

Removed the standalone Llama 2 7B and Mistral 7B rows on slide 3. Added Mixtral 8×7B AQLM 1×16 (13.1 GB), Llama 2 70B including AQLM 2×8 (18.2 GB), and gpt-oss-120b. The OpenAI checkpoint index references 15 root shards totaling 65.2 GB. Exclude the duplicate original/ layout. The Unsloth BF16 conversion occupies 233.7 GB. The updated guides and CSV record all 16 points. Both slide 3 renders matched, other PDF pages retained their text, and the package and guide checks passed.

### December 18 · Preliminary exam pages and GEMM sequence

The outline now has 44 slides and the complete presentation has 54. Both retain their distinct campus cover subtitles. Copy slides 5 and 6 from the unabridged prelim-exam-2025-07-22.pptx into the same positions. Preserve native SmartArt and diagram relationship IDs. The four section dividers use the preliminary exam’s slide 8 Section Header with the full title and a spoken transition.

Slide 7 groups all four INT4 bits by output n and shows x once. The repeated 1011 and 0110 columns yield 14 and 8. Slide 8 clips the survey PDF to the three LUT-GEMM stages. For n = 0 the reconstructed dot product is 54. Updated the slide map, both guides and the checker. Reviewed the rendered introductions and section headers. Pages 2–9 match across decks. LibreOffice preview and package checks passed. PowerPoint playback remains untested.

### December 18 · C7 Platinum figures

Both decks now use the original grouped illustrations from C7.Platinum.pptx. Defense page 12 uses slide 11 for ternary packing, page 14 uses slide 8 for offline and runtime paths, and page 16 uses slide 9 for the architecture. Page 15 keeps the horizontal adaptation of C7 slide 10. Recreated the chart workbook from the seven cached C7 values using XlsxWriter to remove the original external dependency. Matched fallback equation IDs to the native equations so connectors retain their targets in both representations. The two guides and slide map now cover 45 outline pages and 55 complete pages. The package, workbook, preview and guide checks passed. Pages 2–17 render identically across both decks.

### December 18 · Figure typography and example path instructions

Target 20–24 pt for figure text. The only smaller labels allowed are in dense evaluation plots. Keep Duke slide titles, section headers and cover typography. Actual PDF export is 960 × 540 points for 13⅓ × 7½ inches, so point sizes correspond one to one. The checker measures extractable PDF body text and separately validates both example tuples. Embedded raster plot text needs visual review.

[Figure layout code](../scripts/defense_figures.py) enlarges C7 groups, replaces transformed equations with editable text, and redraws dense LUT-GEMM, Vortex, ROG and FrameSkip diagrams. The Vortex LUF timing plot remains in v2-vq slide 4. The revised slide prioritizes the numerical reconstruction example. Keep the original diagrams available in the source decks. The two updated guides explain figure generation. Both presentations passed the package and LibreOffice PDF checks. Native PowerPoint playback remains untested.

[Slide 15](../reports/figures/defense_path_entries.png) follows C7 slide 8’s examples on defense page 14. Fields are destination, source, zero-based input index and sign. The binary path uses (5, 1, 2, +), and the ternary path uses (5, 8, 1, −). The separate tables use example addresses. These tuples illustrate the schedule and do not specify an RTL instruction layout.

### December 18 · Correction to slide 3 interpretation

The DeepSeek-V4.1-Flash-1214 698.85 GB marker is mislabeled if read as all-BF16. I checked GGUF tensor headers at Unsloth revision d84dcdef7b153330554f89c54070152486b12b8f. Shards 2–7 use GGML type 39 (MXFP4) for 543,581,798,400 expert parameters. Shard 8 holds 196,613,849,600 Engram values in type 30 (BF16). The 510.30 GB native release also uses FP4 experts. The Engram table goes from 393.23 GB to roughly 202.76 GB (MXFP8 with scales), explaining nearly all of the 188.55 GB difference. These are two mixed-precision checkpoints. Do not infer a uniform precision ratio from these points. The question was explanatory, so the decks were left unchanged.

### December 18 · Suggested replacement for DeepSeek on slide 3

DeepSeek-V2.5 has a verified 235,741,434,880 BF16 parameters. The official checkpoint is 471.5 GB. The bartowski/DeepSeek-V2.5-GGUF repository lists the same base model. Summed file sizes give 250.6 GB for Q8_0 and 133.4 GB for Q4_0. Label Q4_0 as integer block quantization in a separate legend category from FP4. This is a recommendation only.

### December 18 · NVFP4 alternatives

Verified Hugging Face safetensors shard totals. DeepSeek-R1-0528 has an Unsloth BF16 conversion (1,369.0 GB), native FP8-dominant release (688.6 GB) and NVIDIA NVFP4 release (423.6 GB). Only the last is below 640 GB. DeepSeek-R1-Distill-Llama-70B has an original BF16 checkpoint (141.1 GB) and Kaleto NVFP4 conversion (42.7 GB). The latter pair fits the current chart without extending the axis. No deck change requested.

### December 18 · Final slide 3 selection

Replaced DeepSeek-V4.1 with DeepSeek-R1-0528. Plot only the 688.6 GB FP8 and 423.6 GB NVIDIA NVFP4 releases, each summed over 163 safetensors shards. Omit the Llama 2 13B VQ marker. The 15 remaining points use log ticks starting at 8 GB. The comparison describes aggregate weight capacity assuming sharding. Hardware format support and inference workspace are separate considerations. Updated both decks, guides, notes, CSV, preview and checks. Only page 3 changed in the PDF text comparison. Both exports have identical slide 3 renders.

### December 18 · Slide 3 labeling

Both presentations now label the horizontal axis “GPU memory (GB)” and omit the checkpoint-size footer. Logarithmic placement and the 15 data points are unchanged. Capacity caveats remain in the notes and guides. Both previews and packages passed validation.

### December 18 · Opening and standalone multiplier area

The cover stays first. Slide 2 merges the former first technical slide with the preliminary branches, using only Compressed and Discrete. Keep “Simpler Computation” and “Repeated intermediate results” on separate lines. Slide 3 replaces the MAC comparison with multiplier formats and area. Slide 4 holds the GPU chart. The original preliminary exam slide 6 follows. The current outline has 44 pages and the complete deck has 54. Both exports, slide guides and package checks passed.

The four existing survey results matched cmp00. An isolated run at cmp00 in ~/isca26hw/micro26rcf/playground/defense_mul_p6e15Xbi measured BF16 at 267.750 µm² and E2M1 at 19.782 µm². Both RTL tests passed. The [new script](../scripts/defense_mul.sh) and [six core results](../reports/figures/defense_mul.csv) support the [multiplier figure](../reports/figures/defense_mul.png). NVFP4 is an area model, 19.782 + (81.396 + 397.782)/16 = 49.731 µm² per lane. The FP8 and FP16 multipliers proxy scale combination and block rescaling. Exclude global scaling, accumulation and lookup. VQ uses the FP16 core as requested. The page guides document these assumptions.

### December 18 · Bit-serial GEMM weights

On [slide 6](../reports/figures/defense_bitserial.png), each group now shows its signed weight immediately before b3. Reduced bit cells to 0.40 × 0.42 inches and retained 20 pt type. Generate the four bits from the original signed values. Verified all 12 decoded weights in each deck, matching rendered pages and unchanged text elsewhere. Updated the slide guides.

### December 18 · Presentation overview

[Slide 5](../reports/figures/defense_overview.png) replaces the old introductory diagram. Three editable rows connect LUT accelerators to Platinum and Vortex, mixed-precision operator design to ROG, and the two remaining topics to FrameSkip and Focus. Updated both guides, the generator and validation checks. The two exports render identically on page 5 and the PDF text elsewhere is unchanged.

### December 18 · Proposed opening layout

Created a [standalone slide 2 proposal](../reports/figures/quantization_proposal.pptx) with [rebuild script](../scripts/propose_quantization.py). Keep the bit bars above the orange block and put an illustrative rounding example below. Rounding 0.48 and 0.52 to the nearest 0.25 gives 0.50 for both. For x = 6, both products equal 3. The 64% area reduction is 1 − 143.892/397.782 rounded to a whole percent. The live decks are unchanged pending review.

### December 18 · Five-row overview

Page 5 now uses unnumbered columns for level, work and description in a 1:1:2 layout. The two taller rows emphasize Platinum and Vortex. The literal xxx placeholder for data movement reduction stays until the author names the project. FrameSkip has a separate multimodality row. Only the overview changed in the PDF comparison. Both page guides, PowerPoint files and previews passed validation.

### December 18 · Approved quantization page

Applied the [approved layout](../reports/figures/defense_quantization.png) to slide 2 of both December decks. The generator and proposal share draw_quantization(). The guides include the rounding example and area calculation. The PDF text changed only on slide 2. The five-row overview rendered unchanged. Both presentations passed validation.

### 2026-12-18 — GEMM equations and compact diagrams

- Slides 6 and 7 in both decks use the survey equations `eq:g3:lut-delta` and `eq:g3:lut-lookup`. The builder reads the survey TeX, runs pdfLaTeX and embeds 360 dpi renders with TeX descriptions.
- Kept 20 pt labels. Bit cells are now 0.34 in square. Lookup cells went from 1.32 × 0.63 to 1.00 × 0.41 in. Added bit labels beside the lookup rows and aligned each row with its signed contribution.
- Updated both guides and rendered previews. PDF text changes were confined to slides 6 and 7.
