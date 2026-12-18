# Complete defense presentation

[PowerPoint](../prep/Haoxuan_261215-Dissertation_Complete.pptx) · [Preview](../prep/Haoxuan_261215-Dissertation_Complete.pdf) · 54 slides · Page numbers follow PowerPoint order.

The presentation captions are suggested spoken lines. The author instructions record requests from the conversation. Add new page-specific directions below each instruction.

Revised December 18, 2026. Page 2 adapts slide 5 of the [original preliminary exam](../../previous-writings/prelim-slides/prelim-exam-2025-07-22.pptx). Its slide 8 supplies the section layout. The discussion of reuse draws on section 5.1 of [the survey draft](../../../../moe_ws/quantization_survey/latex-draft/sections/stage3/s3-1-into-the-table.tex) and [the lookup diagram](../../../../moe_ws/quantization_survey/latex-draft/figures/lut-gemm.pdf). Source slide numbers refer to [the uploaded presentations](../../uploads/). The [presentation index](../prep/README.md) maps chapters to slides.

Use the Duke layout shared by C7.Platinum, C1.Vortex-tmp, the November ROG overview and v2-vq. [The generator](../../agents/scripts/build_defense.py) uses the v2-vq master and campus cover, with the matching background from v2-vq.pdf. The function `take()` copies technical content from the indicated slide and applies the shared title layout. The November outline supplies the Platinum charts and selected ROG pages.

**Author instructions on figure typography**

Use 20–24 pt for figures. Dense evaluation plots may use smaller labels. Keep the upper bound at 24 pt unless explicitly requested. The Duke cover, slide titles and section titles retain their template styles.

[Figure layout code](../../agents/scripts/defense_figures.py) adjusts the [base generator](../../agents/scripts/build_defense.py). At 13⅓ × 7½ inches the PDF page is 960 × 540 points. PowerPoint and PDF use 72 points per inch. Inspect the final PDF at its original page size. The checker measures embedded text, while raster plot labels require visual inspection.

## Slide 01 — Hardware Accelerator Design for Efficient Inference of Quantized Deep Neural Networks

**Figure or layout**

Duke campus photograph above the centered title and speaker name.

**Argument**

Quantized inference is the main subject of the defense.

**Author instructions**

Use “Quantized Deep Neural Networks” in the presentation title. Emphasize quantized models.

<!-- Add author instructions here. -->

**Presentation caption**

> Quantization lets us store each weight in fewer bits. What do those bits let us do differently in hardware?

**Figure generation**

Use cover() and the original campus photograph.

## Slide 02 — What quantization brings?

**Figure or layout**

Compare 16 blue bits with eight teal bits at upper left. Connect the orange Quantization block to Compressed and Discrete on the right. Below the bit comparison, show 0.48 and 0.52 rounding to 0.50. Pair the two effects of discrete values with a measured area reduction and a shared product.

**Argument**

Fewer bits reduce storage and traffic. Simpler arithmetic reduces the cost per operation. Repeated intermediate results create opportunities to reuse computation.

**Author instructions**

Merge the first technical page with preliminary exam slide 5. Keep the title page. Use only bit counts and remove GB. Remove the Diverse branch. Use “Simpler Computation” and “Repeated intermediate results” on separate lines for Discrete.

Apply the approved layout with the rounding example and multiplier area comparison.

<!-- Add author instructions here. -->

**Presentation caption**

> Eight bits per weight halves the storage compared with FP16. Now round 0.48 and 0.52 to the nearest quarter. Both become 0.50. For an input of six, both products equal three, so we can compute the product once. We can also make individual multipliers smaller. The next slide compares their areas.

**Figure generation**

Use draw_quantization() in [build_defense.py](../../agents/scripts/build_defense.py) for the editable bit bars, two branches and rounding example. The [synthesis results](../../agents/reports/figures/defense_mul.csv) give 100 × (1 − 143.892 / 397.782) ≈ 64% less multiplier area for INT8 at the same 28 nm, 500 MHz target. The illustrative rounding step is 0.25.

## Slide 03 — Number formats and multiplier area

**Figure or layout**

Seven rows pair each representation with a horizontal bar in square micrometers. Blue shows synthesized multiplier cores. Teal shows the average NVFP4 estimate and the assumed VQ multiplier. Each bar starts at zero.

**Argument**

A format changes both the encoding and the hardware that performs a product. VQ indices compress storage while the selected codebook values can still use FP16 multiplication.

**Author instructions**

Place this slide before the GPU memory figure. Compare BF16, FP16, INT8, FP8, INT4, NVFP4 averaged over a block, and VQ using the FP16 area. Remove the standalone MAC area slide.

<!-- Add author instructions here. -->

**Presentation caption**

> BF16 and FP16 both use sixteen bits. With fewer fraction bits, the BF16 multiplier here occupies about 268 square micrometers, compared with 398 for FP16. NVFP4 shares scaling hardware across sixteen lanes. For VQ, a short index selects FP16 values, so the multiplier still has the FP16 cost.

**Figure generation**

Read [defense_mul.csv](../../agents/reports/figures/defense_mul.csv) in multiplier_areas(). Plot u_core cell area at 500 MHz, TSMC 28 nm HPC+, 0.1 ns clock transition. Exclude wrapper registers, accumulators, memory and control logic. These are pre-layout synthesis results. INT4 and INT8 produce full-width signed products. The floating-point survey cores round to their input format, flush subnormals, and use ChipWare with ieee_compliance=0. The survey’s FP8 is IEEE-style E4M3.

Use the previously verified FP16, FP8, INT8 and INT4 rows in the [survey sweep](../../../../moe_ws/quantization_survey/hardware/pe_sweep_v2/pe_summary_v2.csv). The local summary and the cmp00 copy matched by SHA-256. The [supplemental script](../../agents/scripts/defense_mul.sh) runs BF16 and an exact E2M1 multiplier in a fresh cmp00 directory. The recorded run was defense_mul_p6e15Xbi. BF16 passed 5,001 cycles and E2M1 passed 259 cycles including all 256 operand pairs. The E2M1 result stores the sign and eight magnitude bits in units of ¼.

| Synthesized component | Core area (µm²) | Slack (ps) |
|---|---:|---:|
| mul_bf16xbf16_bf16 | 267.750 | 0 |
| mul_fp4xfp4_exact | 19.782 | 1305 |
| mul_int4xint4_int8 | 28.224 | 1262 |
| mul_int8xint8_int16 | 143.892 | 771 |
| mul_fp8xfp8_fp8 | 81.396 | 372 |
| mul_fp16xfp16_fp16 | 397.782 | 1 |

[NVFP4](https://developer.nvidia.com/nvfp4) shares one E4M3 scale per 16 E2M1 values per operand. Model a block dot product with 16 product lanes, one FP8 multiplier as a proxy for combining scales, and one FP16 multiplier to rescale the block sum. Estimated area per lane = 19.782 + (81.396 + 397.782) / 16 = 49.731 µm². This estimate excludes tensor-wide scaling and accumulation. The VQ example uses two 8-bit codes per eight weights with FP16 codebook values, excluding lookup and reconstruction costs.

To reproduce the supplemental synthesis, run from the thesis root and use the printed directory to retrieve the two new rows.

```bash
ssh cmp00 'bash -s' < agents/scripts/defense_mul.sh
```


## Slide 04 — Which model weights fit in GPU memory?

**Figure or layout**

One horizontal dot plot. Read models from smallest to largest by their largest displayed checkpoint. The x-axis shows decimal GB on a log scale. Each marker gives a checkpoint size. The dashed vertical lines mark GPU capacities.

**Argument**

A checkpoint to the left of a capacity line can fit within that weight budget if fully resident. Additional runtime memory can change the deployment decision. Mixtral has 46.7B parameters. The full Qwen4 release includes its n-gram table and auxiliary weights, bringing the total to 56.8B. The model name alone understates its storage.

**Author instructions**

December 18 replaces the stacked capacity chart with one figure. Put the six requested models on the y-axis, sorted by size. Show GPU memory on the x-axis with a dashed line per capacity. Limit precision markers to formats used on Hugging Face. Remove the standalone Llama 2 7B and Mistral 7B rows. Keep Mixtral 8×7B and add Llama 2 70B and gpt-oss-120b. Keep two-bit VQ for Mixtral and Llama 2 70B. Omit the small Llama 2 13B VQ marker. Replace DeepSeek-V4.1 with DeepSeek-R1-0528 and omit its large BF16 conversion. Retain the five GPU configurations from December 17.

Label the axis “GPU memory (GB)” and omit the checkpoint-size footer. Keep logarithmic spacing.

<!-- Add author instructions here. -->

**Presentation caption**

> The blue triangles put Mixtral and Llama 2 70B below 24 GB each. Now follow the last row across the 640 GB line. The DeepSeek-R1-0528 FP8 checkpoint takes 688.6 GB. With NVFP4, the weights take 423.6 GB and fit across eight 80 GB GPUs. The cache and workspace need additional memory.

**Figure generation**

On December 18, 2026, I queried the Hugging Face model API with `?blobs=true`. The [frozen data](../../agents/reports/figures/defense_weights.csv) record each repository, revision, file pattern and byte count. To reproduce a point, request `https://huggingface.co/api/models/{repo}/revision/{revision}?blobs=true`, sum the sizes of matching files in `siblings` and divide by 10⁹. [memory_plot()](../../agents/scripts/build_defense.py) maps the values to editable PowerPoint shapes using log₂ spacing and rounds only the printed labels.

The selection uses published formats with Hugging Face downloads, including the requested research VQ examples. Download counts are repository-wide and cannot establish the popularity of individual GGUF files. Q8_0 is blockwise INT8. Mixtral uses one 16-bit AQLM index per eight weights. Llama 2 70B uses two 8-bit indices per eight weights. The totals include codebooks and other tensors. Sum both split Q8_0 files for Llama 2 70B. For gpt-oss-120b, count the 15 root shards in [OpenAI’s index](https://huggingface.co/openai/gpt-oss-120b/blob/main/model.safetensors.index.json) once. Exclude the alternate copy in `original/`. The native checkpoint uses MXFP4 experts. The Unsloth BF16 conversion expands the stored weights without recovering lost precision. For DeepSeek-R1-0528, sum 163 safetensors files per release. The official release is predominantly FP8. NVIDIA uses NVFP4 with some higher-precision tensors. The two sizes straddle 640 GB. This comparison assumes sharded weights and makes no claim about native NVFP4 arithmetic on the listed GPUs. File sizes include scales and metadata. GPU allocations vary with repacking, offloading and runtime overhead.

| Model | Format | GB | Hugging Face source |
|---|---|---:|---|
| Llama 2 13B | FP16 / BF16 | 26.03 | [meta-llama/Llama-2-13b-hf](https://huggingface.co/meta-llama/Llama-2-13b-hf/tree/5c31dfb671ce7cfe2d7bb7c04375e44c55e815b1) |
| Llama 2 13B | INT8 Q8_0 | 13.83 | [TheBloke/Llama-2-13B-GGUF](https://huggingface.co/TheBloke/Llama-2-13B-GGUF/tree/b106d1c018ac999af9130b83134fb6b7c5331dea) |
| Mixtral 8×7B | FP16 / BF16 | 93.41 | [mistralai/Mixtral-8x7B-v0.1](https://huggingface.co/mistralai/Mixtral-8x7B-v0.1/tree/fc7ac94680e38d7348cfa806e51218e6273104b0) |
| Mixtral 8×7B | INT8 Q8_0 | 49.62 | [TheBloke/Mixtral-8x7B-v0.1-GGUF](https://huggingface.co/TheBloke/Mixtral-8x7B-v0.1-GGUF/tree/38762deaceb8f976428ab44e4c3ccf927a91132a) |
| Mixtral 8×7B | 2-bit VQ | 13.09 | [ISTA-DASLab/Mixtral-8x7b-AQLM-2Bit-1x16-hf](https://huggingface.co/ISTA-DASLab/Mixtral-8x7b-AQLM-2Bit-1x16-hf/tree/59aebc23ccae3df8244a0569d106efa7e974f15a) |
| Qwen4-35B-A3B | FP16 / BF16 | 113.65 | [Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B/tree/c93e56b88723044caa5fb44d752795e41f7a0cc8) |
| Qwen4-35B-A3B | FP8 | 60.17 | [Qwen/Qwen4-35B-A3B-FP8](https://huggingface.co/Qwen/Qwen4-35B-A3B-FP8/tree/96ea0a8503cae69ab63ba4710bce595e50d2998e) |
| Qwen4-35B-A3B | NVFP4 | 46.88 | [nvidia/Qwen4-35B-A3B-NVFP4](https://huggingface.co/nvidia/Qwen4-35B-A3B-NVFP4/tree/00b1f612ea8c24739c2fc38d010d92ce54349e22) |
| Llama 2 70B | FP16 / BF16 | 137.95 | [meta-llama/Llama-2-70b-hf](https://huggingface.co/meta-llama/Llama-2-70b-hf/tree/3aba440b59558f995867ba6e1f58f21d0336b5bb) |
| Llama 2 70B | INT8 Q8_0 | 73.29 | [TheBloke/Llama-2-70B-GGUF](https://huggingface.co/TheBloke/Llama-2-70B-GGUF/tree/94301663ac62f467d3b2fe8deab5cc288fef7c3a) |
| Llama 2 70B | 2-bit VQ | 18.18 | [ISTA-DASLab/Llama-2-70b-AQLM-2Bit-2x8-hf](https://huggingface.co/ISTA-DASLab/Llama-2-70b-AQLM-2Bit-2x8-hf/tree/5bcef8c573912b46d09d586222e76d9fa59ef735) |
| gpt-oss-120b | FP16 / BF16 | 233.66 | [unsloth/gpt-oss-120b-BF16](https://huggingface.co/unsloth/gpt-oss-120b-BF16/tree/859f0c25dc39736936ad8bc7b946095ffd9a4c69) |
| gpt-oss-120b | MXFP4 | 65.25 | [openai/gpt-oss-120b](https://huggingface.co/openai/gpt-oss-120b/tree/b5c939de8f754692c1647ca79fbf85e8c1e70f8a) |
| DeepSeek-R1-0528 | FP8 | 688.59 | [deepseek-ai/DeepSeek-R1-0528](https://huggingface.co/deepseek-ai/DeepSeek-R1-0528/tree/4236a6af538feda4548eca9ab308586007567f52) |
| DeepSeek-R1-0528 | NVFP4 | 423.63 | [nvidia/DeepSeek-R1-0528-NVFP4](https://huggingface.co/nvidia/DeepSeek-R1-0528-NVFP4/tree/14d2781f5bbc3578387152af672558efc1d093f5) |

Use the NVIDIA specifications for [TITAN RTX, 24 GB](https://www.nvidia.com/en-us/titan/titan-rtx/), [GeForce RTX 5090, 32 GB](https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5090/), [L40, 48 GB](https://www.nvidia.com/en-eu/data-center/l40/), [A100, 80 GB variant](https://www.nvidia.com/en-us/data-center/a100/) and [H100 SXM, 80 GB](https://docs.nvidia.com/reference-architectures/hgx-ai-factory-h100-h200-b200/components). The aggregate tier is 8 × 80 = 640 GB. Model metadata and specifications checked 2026-12-17.

## Slide 05 — Presentation overview

**Figure or layout**

Five unnumbered rows. The left quarter groups the work by level, the next quarter names the project, and the right half gives its purpose. Platinum and Vortex have taller rows and teal names. ROG follows, then xxx and FrameSkip under Others.

**Argument**

Platinum and Vortex use the same lookup principle for different weight representations. ROG addresses the cost of supporting multiple precisions in one operator. The closing topics broaden the discussion to data movement and multimodality.

**Author instructions**

Remove the numbers and give each work its own row. Reserve more space for Platinum and Vortex. Keep the literal placeholder “xxx” for data movement reduction and list FrameSkip separately for multimodality.

<!-- Add author instructions here. -->

**Presentation caption**

> I’ll spend most of the talk on two lookup-table accelerators. Platinum supports integer weights, and Vortex extends the idea to vector-quantized weights. Then I’ll show how ROG shares arithmetic across precisions. I’ll close with data movement reduction and multimodal inference. Let’s start with the repeated sums in bit-serial GEMM.

**Figure generation**

Use presentation_overview() in [build_defense.py](../../agents/scripts/build_defense.py). The architecture label spans both 1.26-inch rows. ROG occupies 0.95 inches, and the two rows under Others each occupy 0.74 inches. Use 20–24 pt editable text and shorter rules inside each group.

## Slide 06 — Bit-serial GEMM with integer weights

**Figure or layout**

The group contribution ΔY_g combines the bit-plane dot products with signed powers of two. One shared x vector at left and one group per output n. Each group begins with a blue w column immediately before b3, followed by b2, b1 and b0. Orange marks 1011 and green marks 0110.

**Argument**

A recurring pattern selects the same activations across different columns and bit positions.

**Author instructions**

Draw the introduction from my quantization survey in ~/moe_ws/quantization_survey/latex-draft.

Show integer GEMM bit planes and mark repeated columns.

Group by n and show x only once. Place the signed weight before each b3 and shrink the bricks.

Include the survey’s ΔY_g equation. Compress the blocks further, especially on page 7. Leave space around the diagram.

<!-- Add author instructions here. -->

**Presentation caption**

> The group contribution ΔY_g combines the bit-plane dot products with signed powers of two. Read the input vector once. In the first group, −2 is encoded as 1110. Now read down the bit columns. The orange pattern selects 2, 5 and 7, giving 14 in three different output columns. The green pattern selects 3 and 5 twice.

**Figure generation**

In `agents/scripts/build_defense.py`, `delta_formula()` reads `eq:g3:lut-delta` from `~/moe_ws/quantization_survey/latex-draft/sections/stage3/s3-1-into-the-table.tex`. Run pdfLaTeX at 23 pt and render at 360 dpi with PyMuPDF. The picture description stores the source TeX. Use 0.34 × 0.34 in bit cells with 20 pt text.

For each signed weight w, extract bits 3 through 0 using `(w >> bit) & 1` so the displayed decimal values and binary codes stay synchronized. The three columns are [5, −2, 3, 5], [2, 1, −5, 2] and [−3, 1, 4, 6]. Use [2, 3, 5, 7] as the shared input.

## Slide 07 — LUT-GEMM reuses the repeated partial sums

**Figure or layout**

Each dot product in ΔY_g becomes a lookup in T_g. The bit weights stay the same. Show only the three LUT-GEMM stages, with matching colors from page 6.

**Argument**

The grouped bits address a precomputed sum. Signed reconstruction still needs negation, shifting and accumulation.

**Author instructions**

Draw the introduction from my quantization survey in ~/moe_ws/quantization_survey/latex-draft.

Follow immediately with the lookup dataflow.

Show only the LUT-GEMM portion of the survey figure.

Include the survey’s ΔY_g equation. Compress the blocks further, especially on page 7. Leave space around the diagram.

<!-- Add author instructions here. -->

**Presentation caption**

> Each dot product in ΔY_g becomes a lookup in T_g. The bit weights stay the same. Build sixteen sums for this input group. Every orange address retrieves 14, and every green address retrieves 8. For output zero, the four reads give −8 × 3 + 4 × 12 + 2 × 8 + 14 = 54.

**Figure generation**

In `agents/scripts/build_defense.py`, `delta_formula()` reads `eq:g3:lut-lookup` from `~/moe_ws/quantization_survey/latex-draft/sections/stage3/s3-1-into-the-table.tex`. Run pdfLaTeX at 23 pt and render at 360 dpi with PyMuPDF. The picture description stores the source TeX. Use 1.00 × 0.41 in lookup cells, 2.30 × 0.34 in table rows and 2.40 × 0.41 in arithmetic cells with 20 pt text.

Use `agents/scripts/defense_figures.py` to recreate panel (b) of the survey lookup PDF as three editable columns. Compute the six displayed sums from [2, 3, 5, 7]. Output zero combines −24, 48, 16 and 14 to give 54.

## Slide 08 — Platinum: Path-Adaptable LUT-Based Accelerator Tailored for Low-Bit Weight Matrix Multiplication

**Figure or layout**

Full section title on the Duke Section Header layout, with a short spoken transition.

**Argument**

Ternary groups change both the lookup address and the cost of table construction.

**Author instructions**

Open Platinum immediately after LUT-GEMM.

Follow the section opener on slide 8 of the preliminary exam.

<!-- Add author instructions here. -->

**Presentation caption**

> Two costs motivate Platinum. First, how do we avoid an extra lookup for ternary weights? Second, how do we build the larger table cheaply?

**Figure generation**

Use chapter() to copy the title-only Section Header from preliminary exam slide 8, replace the title and refresh its number. Keep the transition in speaker notes.

## Slide 09 — Why bit-serial execution wastes work on ternary weights

**Figure or layout**

Two-bit codes beside five ternary values.

**Argument**

The two planes require two reads, while a byte can encode all 243 groups.

**Author instructions**

Explain redundant encoding and computation first. Include T-MAC and adapted Prosperity.

<!-- Add author instructions here. -->

**Presentation caption**

> The weights take just three values. A two-bit signed encoding still allocates four codes. In the bit-serial T-MAC and adapted Prosperity baselines we need two plane lookups and a merge. A direct ternary table answers with one lookup. The trade-off is a larger table.

**Figure generation**

Draw the same five values in two’s complement and as ternary symbols in platinum().

## Slide 10 — The cost of building the table grows exponentially

**Figure or layout**

Bars for 27, 81, 243 and 729 patterns alongside the two scheduling strategies.

**Argument**

Near-complete coverage makes an offline path practical. Updating one position cuts direct construction work by about v×.

**Author instructions**

Cover exponential growth second and explain Prosperity’s online search.

<!-- Add author instructions here. -->

**Presentation caption**

> Let v be the number of weights in one group. Direct construction visits v positions for each of three to the v entries. A path changes one position per step, reducing the work per entry by about v. Prosperity discovers shortcuts online for sparse demand. On BitNet b1.58, only 1.16 percent of entries went unused at a tile size of 1,080. We can plan the full path offline.

**Figure generation**

Scale bar lengths by 3ᵛ/729. Subtract the Platinum paper’s 1.16% unused fraction from 100% for tile size 1,080.

## Slide 11 — Five ternary weights fit in one byte

**Figure or layout**

Use C7’s packing and symmetry illustration across the slide. Put the pack-size evaluation at lower right.

**Argument**

A byte holds the sign and a seven-bit address for five ternary weights.

**Author instructions**

Explain the ternary encoding.

Refer to [C7.Platinum.pptx](../../uploads/C7.Platinum.pptx) for the illustration.

<!-- Add author instructions here. -->

**Presentation caption**

> Start at the center of the diagram. Five two-bit codes require ten bits. Packing the group takes eight bits. Split the code into a sign and a table address. Reordering the addresses lets us schedule dependent updates apart. The pair at left shares address 32 and differs only in sign. The chart shows the storage cost at different group sizes.

**Figure generation**

Scale Group 13 from C7 slide 11 to 11.82 × 2.76 inches. Use the cached chart values in an embedded workbook. The bits-per-weight plot is a small evaluation inset.

## Slide 12 — One table entry serves a vector and its negative

**Figure or layout**

Two opposite vectors and their signed products.

**Argument**

Pairing opposite groups leaves 122 distinct sums including zero.

**Author instructions**

Explain symmetry during construction.

<!-- Add author instructions here. -->

**Presentation caption**

> The dot product is linear in the weights. Negating every weight negates the result, so we store the positive-leading member of each pair. Zero is its own mirror. This leaves 122 logical entries in a physical table with 128 addresses.

**Figure generation**

Evaluate both dot products with [2, 3, 5, 7, 1]. Count (243 − 1)/2 + 1 entries in 128 address slots.

## Slide 13 — Offline paths for binary and ternary tables

**Figure or layout**

Show C7’s binary and ternary shortcut trees beside their runtime table addresses.

**Argument**

Changing the build path lets the same hardware serve both encodings. The ternary path can subtract an input directly.

**Author instructions**

Use the original Platinum illustration and follow it with the horizontal four-stage pipeline.

<!-- Add author instructions here. -->

**Presentation caption**

> Read from left to right. The offline path links groups that differ in one position. At runtime, the activation values fill in those links. The top row builds sums for binary weight planes. The bottom row uses signed updates to produce ternary sums directly. The accelerator switches paths by loading a different schedule.

**Figure generation**

Enlarge C7 slide 8 Group 91 to 11.22 × 5.03 inches. Keep its connectors and use editable 20 pt Unicode equations for the two runtime tables.

## Slide 14 — Two build paths share one four-stage pipeline

**Figure or layout**

Place one binary and one ternary instruction over the horizontal decode, read, compute and write stages.

**Argument**

One schedule format serves both paths by selecting addition or subtraction.

**Author instructions**

Compare both LUTs and turn the pipeline horizontally.

Refer to [C7.Platinum.pptx](../../uploads/C7.Platinum.pptx) for the illustration.

Show concrete examples of a path entry for both modes.

<!-- Add author instructions here. -->

**Presentation caption**

> Each instruction lists the destination, source, zero-based input index and sign. The addresses follow the illustrative tables on the previous slide. In binary mode, load entry 1 and add input 2 to produce entry 5. In ternary mode, load entry 8 and subtract input 1 to produce entry 5. These are different tables. The same four stages execute both instructions.

**Figure generation**

Adapt C7 slide 10 using the addresses on page 13. Order each entry as (destination, source, zero-based input index, sign). For 100 → 101 use (5, 1, 2, +), giving T[5] = T[1] + x₂. For [1, 0, 0] → [1, −1, 0] use (5, 8, 1, −), giving T[5] = T[8] − x₁. The addresses belong to separate illustrative tables.

## Slide 15 — Platinum accelerator architecture

**Figure or layout**

Use the full width for the C7 PE array, build path and reduction tree.

**Argument**

The schedule is shared while each PE builds its local table.

**Author instructions**

Show the overall architecture.

Refer to [C7.Platinum.pptx](../../uploads/C7.Platinum.pptx) for the illustration.

<!-- Add author instructions here. -->

**Presentation caption**

> The path buffer supplies a common schedule to the processing elements. Encoded weights select entries and the aggregator combines the partial sums. During lookup both table ports can read.

**Figure generation**

Resize C7 slide 9 Group 5 to 11.47 × 5.02 inches. Use 20 pt block labels and retain the two-read explanation in speaker notes.

## Slide 16 — Platinum specifications and cost breakdown

**Figure or layout**

Specifications on the left and area and power pies on the right.

**Argument**

Storage dominates area. DRAM and weight reads dominate prefill power.

**Author instructions**

Report PE, accumulator, buffer and DRAM resources alongside both pie charts.

<!-- Add author instructions here. -->

**Presentation caption**

> The design processes eight columns together. Two table reads yield two groups of eight reduction outputs. The pie charts show that on-chip storage dominates area. During BitNet b1.58-3B prefill, DRAM and the weight buffer dominate power. The original chart rounds the area differently from the configuration table.

**Figure generation**

Use the Platinum specs table and render platinum_area_power.pdf unchanged. It labels area 0.954 mm² while the table reports 0.955 mm². Power is 3.207 W for BitNet b1.58-3B prefill. The 2 × 8 output lanes follow from INQUIRE_BATCH and NUM_COLUMNS in cmp00’s b158lut_config.svh. The standalone accumulator count remains unverified.

## Slide 17 — Evaluating ternary inference

**Figure or layout**

Three rows covering BitNet kernels, the hardware model and comparison systems.

**Argument**

Kernel comparisons need matched work and a baseline that isolates ternary support.

**Author instructions**

Present the Platinum evaluation after the specifications.

<!-- Add author instructions here. -->

**Presentation caption**

> We use prefill and decode kernels from three BitNet sizes. The comparison with Platinum’s own bit-serial mode isolates the benefit of the ternary path.

**Figure generation**

Use rows() with the Platinum evaluation settings.

## Slide 18 — Platinum reduces kernel latency

**Figure or layout**

C7.Platinum slide 14 via the November outline. Kernel latency bars by stage.

**Argument**

Platinum improves latency in both prefill and decoding on the reported kernels.

**Author instructions**

Present the Platinum evaluation after the specifications.

<!-- Add author instructions here. -->

**Presentation caption**

> For the three-billion-parameter configuration, Platinum averages 2.15 times the speed of 16-thread T-MAC in prefill and 1.75 times in decoding. These are kernel results.

**Figure generation**

Use take() with the source slide identified above. Preserve its plots and numerical labels.

## Slide 19 — Energy cost of ternary and bit-serial execution

**Figure or layout**

C7.Platinum slide 15 via the November outline. Compare the two Platinum series.

**Argument**

The ternary path avoids separate work on bit planes and uses less energy.

**Author instructions**

Present the Platinum evaluation after the specifications.

<!-- Add author instructions here. -->

**Presentation caption**

> Compare the two modes of the same accelerator. The bit-serial mode consumes 1.31 times the energy of the ternary mode in decoding and 1.34 times in prefill.

**Figure generation**

Use take() with the source slide identified above. Preserve its plots and numerical labels.

## Slide 20 — Vortex: Bridging Extreme Compression and Efficient LLM Inference

**Figure or layout**

Full section title on the Duke Section Header layout, with a short spoken transition.

**Argument**

A learned codebook expands the set of weight groups that lookup can represent.

**Author instructions**

Begin Vortex after Platinum evaluation.

Follow the section opener on slide 8 of the preliminary exam.

<!-- Add author instructions here. -->

**Presentation caption**

> Platinum enumerates all possible ternary patterns. For more general weights we can learn a smaller set of representative vectors and store their indices.

**Figure generation**

Use chapter() to copy the title-only Section Header from preliminary exam slide 8, replace the title and refresh its number. Keep the transition in speaker notes.

## Slide 21 — Vector quantization (VQ)

**Figure or layout**

Show the weight, coarse and residual vectors with their two example indices.

**Argument**

A compact index represents several weights together.

**Author instructions**

Start Vortex with the definition of vector quantization.

<!-- Add author instructions here. -->

**Presentation caption**

> A group of weights now shares a code. The stored indices select codebook vectors that together approximate the original group.

**Figure generation**

Adapt v2-vq slide 2 with four editable components per vector. Add each pair of coarse and residual components to obtain the top row.

## Slide 22 — Why vector quantization compresses weights

**Figure or layout**

Eight FP16 values above two indices.

**Argument**

Two byte indices represent eight weights at two bits each before codebook overhead.

**Author instructions**

Explain the compression ratio.

<!-- Add author instructions here. -->

**Presentation caption**

> Take eight floating-point weights. The first index selects a coarse approximation. The second selects a correction from a residual codebook. Each codebook has 256 entries, so two bytes encode the group. The codebooks are shared across many groups. This is an index storage ratio, excluding codebooks and scales.

**Figure generation**

Draw eight 16-bit cells and two 8-bit codes in vortex(). Compare 128 bits with 16.

## Slide 23 — Why joint quantization can reduce error

**Figure or layout**

v2-vq slide 3. Compare the uniform, nonuniform and two-dimensional plots.

**Argument**

A vector codebook can capture correlations that independent scalar choices miss.

**Author instructions**

Include VQ compression and evaluation results.

<!-- Add author instructions here. -->

**Presentation caption**

> Look at where the points cluster. Moving the representatives toward dense regions helps. Choosing both coordinates jointly lets the representation follow the shape of the distribution.

**Figure generation**

Use take() with the source slide identified above. Preserve its plots and numerical labels.

## Slide 24 — Platinum uses a fixed vector codebook

**Figure or layout**

Two codebooks above a shared lookup equation.

**Argument**

Platinum’s exact ternary enumeration and learned VQ both index precomputed dot products.

**Author instructions**

Connect Platinum encoding to VQ and reuse LUT-GEMM.

<!-- Add author instructions here. -->

**Presentation caption**

> Platinum’s packed ternary group is a special case of an indexed vector representation. Its finite alphabet is exact for ternary weights, while learned vector quantization generally approximates the original group. The sign is folded into the lookup in Platinum. Both designs can precompute the input dot product with each candidate vector.

**Figure generation**

Place both formats over T[i] = x · C[i] and trace one index to the accumulator.

## Slide 25 — Lookup first (LUF) reconstructs the weight operand

**Figure or layout**

Trace the two indices to the codebook vectors and add them before multiplication.

**Argument**

Decoding a compressed weight can consume the time saved by transferring fewer bits.

**Author instructions**

Compare LUF and MUF, emphasizing small batches.

<!-- Add author instructions here. -->

**Presentation caption**

> The conventional path reconstructs each weight before multiplication. Irregular reads and the reconstruction step help explain why the compressed model can run more slowly here.

**Figure generation**

Use the lookup-first order from v2-vq slide 4 and the numerical vectors from the VQ introduction. The GPU timing comparison remains in the source deck.

## Slide 26 — Multiply first (MUF) builds a table of products

**Figure or layout**

Show MXU products, LUU reads and VPU accumulation.

**Argument**

Multiplying the codebook first allows several outputs to reuse one product.

**Author instructions**

Compare LUF and MUF, emphasizing small batches.

<!-- Add author instructions here. -->

**Presentation caption**

> We multiply each input block by the codebook. Each weight index then selects the corresponding result. Outputs that share a code also share this computation.

**Figure generation**

Use the multiply-first example from v2-vq slide 5. Show P[0, 01] + P[1, 10] = 0.5 + 1.0.

## Slide 27 — Why MUF helps at small batch sizes

**Figure or layout**

Two 32-row arrays compare occupied rows during decoding.

**Argument**

The multiply-first schedule exposes more parallel work during decoding.

**Author instructions**

Compare LUF and MUF, emphasizing small batches.

<!-- Add author instructions here. -->

**Presentation caption**

> A single token leaves many rows of the array idle. Computing products for many possible codebook entries gives those rows useful work.

**Figure generation**

Redraw v2-vq slide 6 with 32 equal bands per array. Color one row for LUF and eight rows for MUF.

## Slide 28 — Two execution flows on the hardware

**Figure or layout**

Show hardware execution for prefill and decoding in two horizontal rows.

**Argument**

The preferred order depends on how many input rows can reuse reconstructed weights.

**Author instructions**

Compare LUF and MUF, emphasizing small batches.

<!-- Add author instructions here. -->

**Presentation caption**

> During prefill, many tokens use the same reconstructed weights. During decoding, we can instead keep the inputs in place and build a product table.

**Figure generation**

Use v2-vq slide 8 to trace LUU, MXU and VPU roles in execution order.

## Slide 29 — One architecture supports both execution orders

**Figure or layout**

Dense Vortex datapath and a unit-by-unit comparison of execution orders.

**Argument**

The matrix and lookup units exchange roles between LUF and MUF.

**Author instructions**

Hide SPU and QAU here. Cite EVA at the bottom.

<!-- Add author instructions here. -->

**Presentation caption**

> This view isolates the dense projection datapath. In lookup first, the lookup unit feeds reconstructed weights to the matrix array. In multiply first, the array builds the product table, and the vector unit adds the selected partial sums. EVA uses a related matrix and lookup organization. The next slides add cache quantization and sparsity.

**Figure generation**

Redraw the dense blocks from v2-vq slide 9 with editable shapes in vortex(). Keep the related EVA reference from the Vortex bibliography.

## Slide 30 — Attention: VQ on the KV cache

**Figure or layout**

Separate the key and value paths in two rows.

**Argument**

Attention state changes at runtime, so encoding throughput also matters.

**Author instructions**

Show KV cache quantization on the first attention page.

<!-- Add author instructions here. -->

**Presentation caption**

> Weights can be encoded in advance. Keys and values arrive with each token. Any compression we apply to them has to keep pace with decoding.

**Figure generation**

Use v2-vq slide 10. Show key products followed by lookups above value lookups followed by weighted sums.

## Slide 31 — How the quantization unit encodes a cache vector

**Figure or layout**

A broadcast codebook above parallel matchers and their selected IDs.

**Argument**

A stream of 256 centroids feeds 16 parallel vector searches.

**Author instructions**

Use the second attention page for one QAU quantization.

<!-- Add author instructions here. -->

**Presentation caption**

> The quantization unit, or QAU, holds a four-element key or value vector in each matcher. A stream of 256 centroids passes the matchers. Each matcher keeps the nearest centroid and its index. Sixteen matchers therefore produce sixteen codes per 256 cycles in steady state.

**Figure generation**

Use quant_array_bowen.pdf as the source. Display matchers 0, 1 and 15 with an ellipsis for the intervening units.

## Slide 32 — Contextual sparsity depends on the current token

**Figure or layout**

Loss equation above two activation rows.

**Argument**

For comparable row norms, deleting a small activation removes a small contribution.

**Author instructions**

Introduce contextual sparsity through reconstruction loss.

<!-- Add author instructions here. -->

**Presentation caption**

> For one scalar activation, deleting its weight row changes the linear output by that activation times the row. The squared error depends on both factors. For a fixed row, small inputs therefore make good candidates. For vector-quantized weights we score an entire block of eight activations, so skipping a block can eliminate a complete weight-index access.

**Figure generation**

Subtract the output without row j from xW and square its norm. Highlight values below 0.1 in the illustrative rows.

## Slide 33 — Residual codebooks have different magnitudes

**Figure or layout**

v2-vq slide 11. Compare the two codebook magnitude distributions and pruning choices.

**Argument**

Residual codebooks make different contributions and tolerate different pruning levels.

**Author instructions**

Explain how residual magnitudes affect pruning.

<!-- Add author instructions here. -->

**Presentation caption**

> A small activation does not have the same effect in both codebooks. We prune more aggressively where the contribution is smaller.

**Figure generation**

Use take() with the source slide identified above. Preserve its plots and numerical labels.

## Slide 34 — More sparsity at a fixed reconstruction loss

**Figure or layout**

Two masks for the same coarse and residual contributions.

**Argument**

Separate thresholds can skip three terms instead of two at equal squared error.

**Author instructions**

Show the RVQ opportunity at matched loss.

<!-- Add author instructions here. -->

**Presentation caption**

> In this example a single output receives six positive contributions. Uniform pruning removes one term from each codebook. The alternative drops three small residuals instead. Either removes 0.30 from the same output, so the squared error is 0.09. Real contributions can cancel. Vortex therefore measures reconstruction error on calibration data.

**Figure generation**

Compare 0.25 + 0.05 with 0.05 + 0.10 + 0.15. Both errors square to 0.09. This is a scalar illustration, separate from measured accuracy.

## Slide 35 — Sparsity unit (SPU) dataflow

**Figure or layout**

Two streams from block scores through masks and gathered IDs to MUF.

**Argument**

Codebook thresholds produce different compact streams for the same token.

**Author instructions**

Redraw the SPU flow on one page.

<!-- Add author instructions here. -->

**Presentation caption**

> Read the four block scores from left to right. The coarse codebook retains blocks zero, two and three. A higher threshold for the residual keeps only zero and three. The SPU converts both masks to indices and gathers the selected input blocks with the matching weight codes. MUF executes these compact streams for each token.

**Figure generation**

Apply 0.3 and 0.7 to scores [0.9, 0.1, 0.4, 0.8]. Convert masks 1011 and 1001 to zero-based block IDs and gather matching weight indices.

## Slide 36 — Vortex specifications and evaluation setup

**Figure or layout**

v2-vq slide 13. Hardware configuration and workload list.

**Argument**

The comparison fixes the hardware assumptions and identifies the precision used by each baseline.

**Author instructions**

Include VQ compression and evaluation results.

<!-- Add author instructions here. -->

**Presentation caption**

> We evaluate Llama 2 and Mistral models with two-bit weight representations. The timing and energy results come from simulation, and we check accuracy separately across six tasks.

**Figure generation**

Use take() with the source slide identified above. Preserve its plots and numerical labels.

## Slide 37 — Accuracy at different sparsity levels

**Figure or layout**

v2-vq slide 15. Compare the curves at a common accuracy target.

**Argument**

Allocating sparsity separately by codebook can preserve accuracy at higher sparsity.

**Author instructions**

Include VQ compression and evaluation results.

<!-- Add author instructions here. -->

**Presentation caption**

> Hold the accuracy target fixed and read across the curves. The different thresholds let us skip more work while preserving the target in these experiments.

**Figure generation**

Use take() with the source slide identified above. Preserve its plots and numerical labels.

## Slide 38 — Vortex end-to-end speedup and energy

**Figure or layout**

v2-vq slide 17. Paired end-to-end speedup and energy plots.

**Argument**

End-to-end gains depend on the reference accelerator.

**Author instructions**

Include VQ compression and evaluation results.

<!-- Add author instructions here. -->

**Presentation caption**

> Across the evaluated workloads, Vortex averages 22.4 times the speed of the conventional systolic array. Against FIGLUT, a lookup accelerator, the average speedup is 8.03 times.

**Figure generation**

Use take() with the source slide identified above. Preserve its plots and numerical labels.

## Slide 39 — Ablation: where the gains come from

**Figure or layout**

v2-vq slide 20. Compare the successive weight, attention and sparsity configurations.

**Argument**

The relative contribution of each optimization changes with workload composition.

**Author instructions**

Include VQ compression and evaluation results.

<!-- Add author instructions here. -->

**Presentation caption**

> Start with weight compression and then add attention compression and input sparsity. The longer decoding workload gives attention traffic a larger role.

**Figure generation**

Use take() with the source slide identified above. Preserve its plots and numerical labels.

## Slide 40 — LUF vs. MUF across batch sizes

**Figure or layout**

v2-vq slide 21. Trace where the two latency curves cross.

**Argument**

The crossover explains why Vortex retains both execution orders.

**Author instructions**

Include VQ compression and evaluation results.

<!-- Add author instructions here. -->

**Presentation caption**

> At small batch sizes the product table makes better use of the array. As more tokens share a weight, reconstructing it first becomes more attractive.

**Figure generation**

Use take() with the source slide identified above. Preserve its plots and numerical labels.

## Slide 41 — ROG: Reconfigurable Operator Auto-Generation

**Figure or layout**

Full section title on the Duke Section Header layout, with a short spoken transition.

**Argument**

Mixed precision creates opportunities for operator sharing.

**Author instructions**

Put ROG after Vortex.

Follow the section opener on slide 8 of the preliminary exam.

<!-- Add author instructions here. -->

**Presentation caption**

> The previous designs specialize computation for quantized models. Supporting several formats raises another question. How do we avoid paying the full area of a separate datapath for every format?

**Figure generation**

Use chapter() to copy the title-only Section Header from preliminary exam slide 8, replace the title and refresh its number. Keep the transition in speaker notes.

## Slide 42 — Mutually exclusive modes can share arithmetic

**Figure or layout**

Compare separate and shared hardware in two horizontal dataflows.

**Argument**

Mutually exclusive operations may share hardware if the selection logic is affordable.

**Author instructions**

Present ROG after Vortex and distinguish the example from benchmark results.

<!-- Add author instructions here. -->

**Presentation caption**

> Only one mode is active at a time. The shared circuit must still compute the correct result in every mode, including the cost and delay of selecting operands.

**Figure generation**

Redraw the November ROG overview slide 2 around operand selection and the shared arithmetic unit.

## Slide 43 — Sharing two multipliers across FP16 and dual INT8

**Figure or layout**

Two colored multiplier lanes and the significand expansion.

**Argument**

Two 8 × 8 units can serve independent integer products or two FP16 partial products.

**Author instructions**

Show an FP16 and dual INT8 merge.

<!-- Add author instructions here. -->

**Presentation caption**

> For normal FP16 numbers, split each eleven-bit significand into its low eight bits and high three bits. The two physical multipliers either serve independent integer lanes or form two partial products. The remaining terms use smaller hardware. This illustrative unsigned example omits exponent arithmetic, rounding and exceptional cases. Signed integers require sign handling. No area claim is attached to this example.

**Figure generation**

Use merge_example(). Split normal significands into eight low bits and three high bits. Zero-extend h. The two other terms need smaller multipliers. This unsigned example omits FP control, signed correction and measured costs.

## Slide 44 — Cedar rewrites each new design with an agent

**Figure or layout**

Show the Cedar flow above area and cost measurements.

**Argument**

Calling a language model for each design repeats optimization expense.

**Author instructions**

Present ROG after Vortex and distinguish the example from benchmark results.

<!-- Add author instructions here. -->

**Presentation caption**

> Cedar can rewrite the entire circuit. That can save considerable area, but a new circuit requires another series of model calls.

**Figure generation**

Use the November operator overview slide 3. Keep the two per-stage area reductions separate.

## Slide 45 — ROG derives reusable rules from sample designs

**Figure or layout**

Separate one-time rule development from execution on a new design.

**Argument**

ROG turns rewrites observed during development into reusable transformations.

**Author instructions**

Present ROG after Vortex and distinguish the example from benchmark results.

<!-- Add author instructions here. -->

**Presentation caption**

> We examine how agents optimized a few examples, extract rules and check their conditions. The resulting optimizer runs on a new design without calling an agent.

**Figure generation**

Use the November operator overview slide 4. Lay out both phases as four operations each.

## Slide 46 — A butterfly operator illustrates the merge

**Figure or layout**

Show the butterfly area after each rewrite, merge and implementation step.

**Argument**

An example from modular arithmetic demonstrates how ROG exposes sharing and checks timing.

**Author instructions**

Present ROG after Vortex and distinguish the example from benchmark results.

<!-- Add author instructions here. -->

**Presentation caption**

> This example combines forward and inverse butterfly operations. Follow the area after each transformation and the final delay check. It illustrates the general optimizer outside neural inference.

**Figure generation**

Use the November operator overview slide 5 and the four synthesis results for t16. Retain the details of the datapath in speaker notes.

## Slide 47 — Comparing designs at a common timing target

**Figure or layout**

Three rows for the separate design, timing checks and the benchmark metric.

**Argument**

Normalize each design to its own separate implementation before aggregating.

**Author instructions**

Present ROG after Vortex and distinguish the example from benchmark results.

<!-- Add author instructions here. -->

**Presentation caption**

> We simulate each mode and check timing against a common target for that task. Six of the twenty-one tasks contributed to development, so the aggregate includes those tasks.

**Figure generation**

Use rows() with the ROG benchmark protocol.

## Slide 48 — ROG reduces synthesized area by 21.4% on ROBench-21

**Figure or layout**

November operator overview slide 6. Normalized area and accumulated model costs.

**Argument**

ROG trades some of Cedar’s area savings for zero per-design language model calls.

**Author instructions**

Present ROG after Vortex and distinguish the example from benchmark results.

<!-- Add author instructions here. -->

**Presentation caption**

> Across ROBench-21, ROG reduces synthesized area by 21.4 percent relative to separate units. Cedar reduces it further, at the cost of repeated model calls.

**Figure generation**

Use take() with the source slide identified above. Preserve its plots and numerical labels.

## Slide 49 — Rewriting before merging exposes more sharing

**Figure or layout**

ROG paper Figure 6 and ablation text, restated as a cumulative table.

**Argument**

Rewriting before merging exposes more sharing than a direct merge.

**Author instructions**

Present ROG after Vortex and distinguish the example from benchmark results.

<!-- Add author instructions here. -->

**Presentation caption**

> Direct merging saves 5.6 percent. Rewriting followed by merging saves 13.9 percent against the same baseline. Implementation choices and timing repair bring the total to 21.4 percent.

**Figure generation**

Use table() to typeset the ROG ablation results.

## Slide 50 — Other doctoral research: FrameSkip and Focus

**Figure or layout**

Full section title on the Duke Section Header layout, with a short spoken transition.

**Argument**

The closing section moves from arithmetic to visual redundancy.

**Author instructions**

Group FrameSkip and brief Focus coverage under other work.

Follow the section opener on slide 8 of the preliminary exam.

<!-- Add author instructions here. -->

**Presentation caption**

> I will close with two related projects on visual redundancy.

**Figure generation**

Use chapter() to copy the title-only Section Header from preliminary exam slide 8, replace the title and refresh its number. Keep the transition in speaker notes.

## Slide 51 — FrameSkip: which frames answer the question?

**Figure or layout**

Frame traces and two sampling risks.

**Argument**

Uniform sampling can miss a short event. Dense sampling can repeat evidence.

**Author instructions**

Give FrameSkip one motivation page.

<!-- Add author instructions here. -->

**Presentation caption**

> This project extends the discussion to video-language inference. Imagine asking which ingredient entered the pan first. A sparse sample may miss the event, while a dense sample can send nearly identical images to the model. Query relevance varies dramatically across clips.

**Figure generation**

Render example_selects.pdf from the FrameSkip paper beside the two risks.

## Slide 52 — FrameSkip: relevance selection and deduplication

**Figure or layout**

Two horizontal rows trace relevance selection and temporal deduplication.

**Argument**

Query ranking and deduplication reduce the visual sequence before inference.

**Author instructions**

Use the second FrameSkip page for the flow.

<!-- Add author instructions here. -->

**Presentation caption**

> We rank frames against the question, group similar candidates and retain a representative in temporal order. With thresholds tuned by dataset, simulated speedups over 64 uniform frames are 2.42 times on LongVideoBench and 2.39 times on VideoMME, including scoring.

**Figure generation**

Use the FrameSkip method_overview.pdf flow. Trace 128 sampled frames to at most 16 candidates and an average of 13.5 retained frames.

## Slide 53 — Focus reuses results for similar feature vectors

**Figure or layout**

One comparison of feature-vector reuse and whole-frame selection. Cite Wei and colleagues, HPCA 2026.

**Argument**

Focus is a related collaboration. FrameSkip extends its evaluation simulator.

**Author instructions**

Keep Focus brief as other work completed during the doctorate.

<!-- Add author instructions here. -->

**Presentation caption**

> I also worked with Chiyue Wei and colleagues on Focus. It reuses results for similar feature vectors. FrameSkip makes a decision at the level of whole frames. We extended the Focus simulator for that study.

**Figure generation**

Use the two editable columns in build() for the comparison.

## Slide 54 — Future work

**Figure or layout**

Title only.

**Argument**

Reserved for later discussion.

**Author instructions**

Leave Future work empty for now.

<!-- Add author instructions here. -->

**Presentation caption**

> [Reserved. No narration.]

**Figure generation**

Create a standard page without body shapes or narration.
