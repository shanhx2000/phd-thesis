# November advisor outline · archive

[PowerPoint](../prep/Haoxuan_261119-Dissertation_Outline_prep.pptx) · 29 slides · Page numbers follow PowerPoint order.

The presentation captions are suggested spoken lines. The author instructions record requests from the conversation. Add new page-specific directions below each instruction.

Historical deck from November 19, 2026. Its project list, status and discussion prompts reflect that meeting. The December scope changes apply to the active decks.

## Slide 01 — Final Dissertation Draft Efficient Inference for Quantized Deep Neural Networks

**Figure or layout**

Original title and meeting date.

**Argument**

This was an early proposal for the dissertation scope.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> I want to discuss which projects fit the dissertation and how to connect them.

## Slide 02 — Candidate works

**Figure or layout**

Five-row list of projects, venues and status at the November meeting.

**Argument**

The candidate list was wider than the eventual dissertation.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> Here are the five candidates. I would like to decide which ones support the central research question.

## Slide 03 — Research focus

**Figure or layout**

Map of operator design, architecture and communication.

**Argument**

The initial outline grouped projects by hardware design level.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> One way to organize these projects is by the hardware decisions they address, from individual operators to communication.

## Slide 04 — Background (Chapter 2)

**Figure or layout**

Four background sections from the November manuscript.

**Argument**

Model growth motivates quantization and creates opportunities for reuse.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> I will move from model growth and deployment costs to quantization and the repeated computations it exposes.

## Slide 05 — ROG

**Figure or layout**

ROG section divider with the proposed slide sequence.

**Argument**

Automatic operator generation addresses the cost of supporting multiple arithmetic formats.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> I will start with the design of a unit that can serve several mutually exclusive modes.

## Slide 06 — Reconfigurable operators

**Figure or layout**

November operator overview slide 2. Separate and merged datapaths.

**Argument**

Mutually exclusive operations may share hardware if the selection logic is affordable.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> Only one mode is active at a time. The shared circuit must still compute the correct result in every mode, including the cost and delay of selecting operands.

## Slide 07 — Our flow: agents out of the per-design loop

**Figure or layout**

November operator overview slide 4. Separate the development loop from per-design execution.

**Argument**

ROG turns rewrites observed during development into reusable transformations.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> We examine how agents optimized a few examples, extract rules and check their conditions. The resulting optimizer runs on a new design without calling an agent.

## Slide 08 — Main results

**Figure or layout**

November operator overview slide 6. Normalized area and accumulated model costs.

**Argument**

ROG trades some of Cedar’s area savings for zero per-design language model calls.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> Across ROBench-21, ROG reduces synthesized area by 21.4 percent relative to separate units. Cedar reduces it further, at the cost of repeated model calls.

## Slide 09 — Platinum

**Figure or layout**

Platinum divider with publication and chapter topics.

**Argument**

Ternary weight patterns offer reusable partial sums.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> Platinum asks how we can build lookup tables efficiently enough to benefit from repeated weight patterns.

## Slide 10 — LUT-based Computation

**Figure or layout**

C7.Platinum slide 4. Trace the four rows for inputs −2 and 5.

**Argument**

Two binary weights select one of four possible partial sums.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> Both inputs selected gives three. Selecting only the second gives five. Once those entries exist, every output with the same pattern can read its answer.

## Slide 11 — Introduction

**Figure or layout**

C7.Platinum slide 8. Point to the offline paths and runtime table.

**Argument**

Different schedules support bit-serial and ternary arithmetic on shared hardware.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> On the left we decide which sum to start from and what to add or subtract. On the right the hardware follows that schedule with the current inputs.

## Slide 12 — Platinum Accelerator Architecture

**Figure or layout**

C7.Platinum slide 9. Trace the buffers, local tables and aggregators.

**Argument**

The array exploits reuse locally while encoded weights select entries.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> The buffers feed each processing element. It builds a local table, reads the entries selected by the weights and passes the partial results to an aggregator.

## Slide 13 — Kernel-level latency evaluation results

**Figure or layout**

C7.Platinum slide 14 via the November outline. Kernel latency bars by stage.

**Argument**

Platinum improves latency in both prefill and decoding on the reported kernels.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> For the three-billion-parameter configuration, Platinum averages 2.15 times the speed of 16-thread T-MAC in prefill and 1.75 times in decoding. These are kernel results.

## Slide 14 — Kernel-level energy evaluation results

**Figure or layout**

C7.Platinum slide 15 via the November outline. Compare the two Platinum series.

**Argument**

The ternary path avoids separate work on bit planes and uses less energy.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> Compare the two modes of the same accelerator. The bit-serial mode consumes 1.31 times the energy of the ternary mode in decoding and 1.34 times in prefill.

## Slide 15 — Vortex

**Figure or layout**

Vortex divider with the original presentation outline.

**Argument**

Vector quantization introduces a second use of lookup tables.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> A codebook gives us another way to reuse work. The question is where to perform the multiplication.

## Slide 16 — Motivation: Challenges of compression

**Figure or layout**

C1.Vortex-tmp slide 2, compression challenges.

**Argument**

Vector decoding and irregular memory access can limit acceleration.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> We save storage by encoding vectors, but the accelerator has to recover their contributions efficiently.

## Slide 17 — Multiply-First (MUF)

**Figure or layout**

C1.Vortex-tmp slide 5, multiply-first dataflow.

**Argument**

Multiplying the codebook first can improve utilization in decoding.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> Compute products for the possible codebook entries and use the stored indices to select the results.

## Slide 18 — Exploit contextual sparsity for VQ weights

**Figure or layout**

C1.Vortex-tmp slide 6, activation pruning and codebook importance.

**Argument**

Not every codebook contributes equally to each output.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> For a small activation, we may be able to skip a residual contribution while retaining the more important one.

## Slide 19 — Hardware Overview

**Figure or layout**

C1.Vortex-tmp slide 7, hardware block diagram.

**Argument**

A shared array and lookup buffers support both execution orders.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> The same buffers can hold weights during reconstruction or partial sums after multiplication.

## Slide 20 — End-to-end Evaluation

**Figure or layout**

C1.Vortex-tmp slide 10, latency and energy comparisons.

**Argument**

The end-to-end comparison varies model and decode length.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> Here the input length stays at 512 while the model and decoding length vary. Read each comparison against its stated baseline.

## Slide 21 — DyP-MoE

**Figure or layout**

DyP-MoE divider for the historical wafer-scale project.

**Argument**

Precision choices affect both arithmetic and communication in mixture-of-experts models.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> This ongoing project asks how weight and activation precision affect a distributed mixture-of-experts system.

## Slide 22 — Background

**Figure or layout**

November 5 meeting slide 2, die utilization and communication.

**Argument**

Compute pressure and data transfers motivate distinct precision controls.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> Some dies spend most of their time computing, while expert sharing also adds traffic. Those costs point to two precision choices.

## Slide 23 — Mixed weight precision

**Figure or layout**

November 5 meeting slide 3, tile precision and routing.

**Argument**

A stored code can supply several effective precisions.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> We can choose how many leading bits of each tile to read. Routing adds a second opportunity to adapt precision.

## Slide 24 — Mixed activation precision

**Figure or layout**

November 5 meeting slide 7, model-specific comparisons.

**Argument**

The effect of adaptive activation precision varies by model.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> The uniform baseline remains competitive for one model. The dynamic rule helps over a wider range on the other.

## Slide 25 — Frame-Skip

**Figure or layout**

Frame-Skip divider and the original scope question.

**Argument**

The November outline treated video inference as a possible extension.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> This project moves from compressed weights to repeated information in the input video.

## Slide 26 — Frame-Skipping Scheme

**Figure or layout**

6B_HS_Duke slide 6, two-stage filtering diagram.

**Argument**

Relevance and visual similarity remove different kinds of unnecessary frames.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> We first keep frames that match the question. We then remove similar frames from that smaller set.

## Slide 27 — Frame-Skipping Architecture

**Figure or layout**

6B_HS_Duke slide 9, controller and shared systolic array.

**Argument**

The selection hardware schedules scoring on the existing array.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> This controller uses the main compute array to score frames and compare candidates before inference.

## Slide 28 — Hardware Evaluation

**Figure or layout**

6B_HS_Duke slide 12, estimated speed and energy including scoring.

**Argument**

Scoring consumes a growing fraction of execution time as fewer frames remain.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> The matching model costs time, even when very few frames reach the main model. The bars without scoring show the upper bound.

## Slide 29 — Discussion

**Figure or layout**

Original discussion prompts on scope, sequence and scheduling.

**Argument**

The purpose of this meeting was to decide what belonged in the dissertation.

**Author instructions**

<!-- Add author instructions here. -->

**Presentation caption**

> Which projects make the strongest case together, and what order would help the committee follow them?
