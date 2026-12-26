# 🎁 A New Year’s gift for Strix Halo — DACAN NVFP4 on Gufo

**DACAN on Gufo 0.45.0** · Community patch by Dreika · Linux / ROCm / gfx1151

When [u/fedeizzo shared the Gufo team’s Christmas release](https://www.reddit.com/r/StrixHalo/comments/1yswxq9/a_christmas_gift_from_the_gufos_team_a_new_big/), we had one question. Could the same APU run a Qwen4 model with NVFP4 experts and still get past 150 tokens/s?

**t19 · 152.72 output tokens/s on mixed prompts and 4,427.8 input tokens/s at exactly 4,096 tokens.** On 40 structured requests we got the same 40 correct answers in 65.14 seconds, down from 71.29 seconds on t17. The biggest change since t17 was the number of tokens the model needed to finish.

![DACAN t19 generation, prompt processing and time to answer](results.svg)

[Get the patch](gufo-dacan.patch) · [Inspect the measurements](generation-t19.csv) · [Upstream release](https://github.com/gufo-org/gufo/releases/tag/v0.45.0) · [Gufo benchmarks](https://gufo.blog/benchmarks)

## What changed in t19?

We kept t18’s arithmetic and moved the byte offset into the NVFP4 lookup table. The paired kernel now uses a smaller output buffer, skips empty tiles and reads four scales together. Set `GUFO_NV_OPT=7` to enable all three changes. The default is zero.

### How often did we clear 4,400?

| Uncached input tokens | Paired prompts | t18 median | t19 median | t19 wins |
|---:|---:|---:|---:|---:|
| 4,096 | 18 | 4,420.9 | 4,427.8 | 11 |
| 4,123 | 18 | 4,403.5 | 4,408.2 | 10 |
| 8,219 | 6 | 4,410.5 | 4,415.7 | 6 |

We reversed the run order halfway through each synthetic digit workload. At exactly 4,096 tokens, t19 cleared 4,400 on 16 of 18 prompts, ranging from 4,362.6 to 4,440.9. The median paired gain was 5.6 tokens/s. The spread is too large to claim a reliable win over t18. After a long generation run, three further 4,123-token samples had a median of 4,394.4. [Exact 4K](exact-4k.csv) · [Other lengths](lengths.csv) · [Generation and follow-up samples](generation-t19.csv)

### Time to a complete answer

| Requests | t17 | t18 | t19 | t19 checks |
|---|---:|---:|---:|---|
| 40 structured | 71.286 s | 65.132 s | 65.137 s | 40 correct |
| 17 with recorded tool results | 20.179 s | 19.216 s | 19.211 s | 17 matched t18 |
| 16 held out | 26.865 s | 26.207 s | 26.209 s | 15 correct |

These are summed server durations on fixed requests. On the first 40, output dropped from 11,188 tokens on t17 to 9,811 on t19, saving **8.6%** in time. Across all 73, t19 matched t18 on visible answers, tool calls, output lengths and stop reasons. Both counted five events where there were six. [Replay data](replay-t19.csv) · [Earlier builds](replay-history.csv) · [Holdout control](holdout-history.csv)

We also ran the installed Hermes CLI with isolated workspaces. Five of six short requests from previous sessions passed. One missed a final period. On 19 practical tasks we counted 16 passes, including two code repairs verified by tests. One recommendation reused a port for two services, one confused timer enablement with current activity, and one CLI run returned an error despite giving the correct route. Its retry passed. These checks cover one small suite without a paired t17 CLI baseline.

Run `python3 chart.py` to regenerate the t19 and t17 charts. The Swift comparison below uses the last build tested on both models.

## DACAN vs Swift Q8_0 · t17 archive

![Gufo t17. DACAN and Swift Q8 generation, prefill and first-token latency with the earlier t12 prefill baseline.](results-t17.svg)

**Same t17 binary, same DFlash2 Q4_K_M, same prompts.** We reran both models on one Strix Halo machine, DACAN first, then Swift in a fresh process. For 4,608 output tokens across 12 mixed prompts, DACAN took **30.17 s** and Swift took **39.14 s**. That gives DACAN **29.7% higher throughput** on this run.

| Model on t17 | Mixed output tok/s | High output tok/s | Russian off / high | Prefill tok/s at 1,572 | First token, ms |
|:--|--:|--:|--:|--:|--:|
| DACAN | 152.73 | 144.67 | 94.05 / 104.16 | 4,255.1 | 372.8 |
| Swift Q8_0 | 117.72 | 121.23 | 77.68 / 85.54 | 3,977.0 | 398.2 |

On high reasoning DACAN produced 13,651 tokens in 94.36 s and Swift produced 11,092 in 91.49 s. Different output lengths affect completion time. Swift missed the last-number check on the repeated 1,572-token input while DACAN passed. One check cannot establish general quality.

### How prefill scales

Median server timings across three different random digit sequences per length, same inputs on both models. Each request used high reasoning with a one-token output limit. All input tokens were uncached. These synthetic probes measure processing speed only.

| Input tokens | DACAN tok/s | Swift Q8_0 tok/s | DACAN vs Swift | DACAN first token | Swift first token |
|--:|--:|--:|--:|--:|--:|
| 411 | 2,813.4 | 2,499.2 | +12.6% | 149.8 ms | 167.8 ms |
| 1,563 | 4,184.3 | 3,903.1 | +7.2% | 376.8 ms | 402.8 ms |
| 4,123 | 4,421.7 | 4,289.8 | +3.1% | 934.9 ms | 963.7 ms |
| 8,219 | 4,419.5 | 4,377.4 | +1.0% | 1,862.3 ms | 1,880.0 ms |

Run `python3 compare.py` with Python 3.10+ to recompute the [matched results](matched.csv). Both runs used context 262,144, one client, temperature 0, top_k 1 and the environment below. For each model the first four rows are controls, followed by 12 mixed, eight high and 12 prefill probes. The three sweeps use Python's `random.Random(10000 * repeat + size)`, repeat 0–2, sizes 384, 1536, 4096 and 8192 in order. Join `size // 2` draws of `randrange(10)` with spaces and append ` Return just the last digit.` including the leading space. Lengths above include the chat template.

The [older nv4 results](reference.csv) are historical. The drafter comparison and original Hermes measurements below come from the original t12 campaign. Small differences between runs are expected.

### Checking the change from t12

On [the earlier t12 run](matched-t12.csv), DACAN produced 152.58 tokens/s on mixed prompts and 144.58 with high reasoning. The t17 rerun matched t12 on visible text after trimming, output length and finish reason for all 12 mixed and eight high prompts. One Rust answer hit the 2,048-token cap on both versions. Hidden reasoning was outside the comparison.

In a separate 6,144-token high-reasoning run both builds finished the Rust answer at 2,838 tokens with identical visible text. We did not compile the generated Rust. On 4,460- and 5,686-token inputs both models returned correct numbers inside Markdown fences, so neither met a strict raw JSON requirement.

### What changed in Hermes?

The first t17 run passed 13 automated checks in isolated Hermes CLI workspaces. Manual review caught a limitation of the checks. The model found both references to port 9090 but treated two services as aliases without evidence. A t12 control made the same mistake.

We recorded 17 requests from seven sandbox tasks, including tool results, then replayed the same request bodies on both binaries with greedy decoding. Each server saw the same cached token counts. Visible answers or normalized tool calls matched in 12 of 17 requests. The other five differed in wording, tool choice or recommendation. With a cold cache, both builds assigned port 9090 twice on the ambiguous task. After the same preceding request, t17 chose distinct ports and t12 retained the collision. A replay uses fixed tool outputs and does not execute new tool calls.

With a single 3,863-token prompt and a cold cache, the first visible change appeared between t13 and t14, when we changed how the kernel converts NVFP4 to FP16. The same t17 answer came back with panel settings 0, 3 and 7. This isolates the change to a build boundary. We have not established an instruction-level cause.

We then specified that all services listen on the same host and must have distinct ports. We ran 12 port assignments and eight registry lookups, then reversed the build order with new values. Both versions returned the correct JSON on all 40 tasks. The [paired counts](replay.csv) cover 61 request pairs. Each exact JSON score requires a parseable response with the expected keys and values. The test contexts remain private.

### Time to a complete answer

On the 40 structured requests, t17 was faster on 23 individual requests but took **71.29 s in total vs 66.36 s** for t12. Total generated tokens including reasoning rose from 9,811 to 11,188. Effective throughput rose from 147.83 to 156.95 tokens/s. The difference in elapsed time came mainly from port assignments. The separate 17-request replay took 20.18 s on t17 and 19.33 s on t12. See the [server-side times](replay-timing.csv). These are sums of request durations, excluding model startup and actual tool execution. Higher throughput does not guarantee a shorter wait for an agent response.

Run `python3 chart.py` to recreate the chart. The 4K and 8K figures are medians, not guaranteed rates for arbitrary prompts. The t17 comparison used DFlash2 only. The older MTP and direct-generation numbers below are included for context.

## What’s in the patch

* GGUF type 40 support for the tested Qwen4 35B-A3B DACAN layout. NVFP4 experts use 36 bytes per 64 values. The model keeps its Q8_0 dense weights.
* Per-expert F32 scales on gate, up and down projections. Gate and up are scaled before SwiGLU.
* ROCm kernels for short routed passes and batched verification, striped work ordering for repeated experts, and an opt-in WMMA path.
* Changes to shared Qwen4 arithmetic and speculative verification to address output divergence between direct and drafted runs.

This is an experimental downstream patch. It touches shared Qwen4 paths. Other models, graphics targets, vision and concurrent serving remain untested. Keep a separate build. Diagnostic trace flags can log sensitive inference details and should stay off during normal use.

## Original t12 prefill and time to first token

Prefill measures how fast Gufo processes input. On the first request of two **Hermes** runs with DFlash2 Q4_K_M, Gufo processed all **3,365 input tokens** with zero cache hits. Run 1 reached **3,681.0 tokens/s** with the first token at **919.4 ms**. Run 2 reached **3,580.3 tokens/s** with the first token at **945.1 ms**.

For a comparison across all four modes, we used the same 1,572-token control with a repeated number sequence and a one-token answer. Each mode ran it once. Short prompts show how much input length matters.

| Mode | 1,572 tokens, input tok/s | First token, ms | Short mix, input tok/s | Short high, input tok/s |
|:--|--:|--:|--:|--:|
| DFlash2 Q4_K_M | 3,689.4 | 429.5 | 737.6 | 710.0 |
| DFlash2 Q6_K | 3,685.5 | 429.8 | 738.7 | — |
| MTP Q8_0 | 3,619.7 | 437.6 | 736.3 | 707.1 |
| Direct | 3,747.0 | 422.8 | 741.9 | — |

The first two columns refer to the control. Short columns show the median per-request prefill rate for 12 mixed prompts (48–77 input tokens) and eight high-reasoning prompts (47–76). [Server timings](prefill.csv) include input lengths, cache counts and time to first token. All rows have zero cached tokens. These samples cover inputs up to 3,365 tokens. Small differences between single runs may reflect noise.

## Picking a drafter for generation on t12

[View the original t12 drafter and comparison chart](drafters-t12.svg)

| Draft mode | Mixed, off | Mixed, high | Russian, off | Russian, high |
|:--|--:|--:|--:|--:|
| DFlash2 Q4_K_M | **152.63** | **144.62** | 94.03 | 104.13 |
| DFlash2 Q6_K | 149.50 | — | 92.11 | — |
| MTP Q8_0 | 123.25 | 124.43 | **108.12** | **109.38** |
| Direct | 74.15 | — | 74.02 | — |

All numbers are tokens/s. Direct uses the **same patched engine and weights** with speculation off. The 2.06× ratio measures the effect of DFlash2 in this run. Stock Gufo 0.45.0 lacked the required loader path for this model. A dash means unmeasured.

**Machine** · AMD Ryzen AI Max+ PRO 495, Radeon 8065S, 128 GB unified memory. One local client, sequential non-streaming requests, 262,144 configured context, temperature 0, top_k 1. Short prompts do not fill the context window.

**Method** · Sum of completion tokens divided by summed HTTP wall time, including prompt processing. Loading and four controls excluded. One run per reported configuration. Off used 12 prompts across code, JSON, math, SQL, prose and Russian, all capped at 384 tokens. High used a separate eight-prompt set with a 2,048-token cap. One high answer reached the cap. The two Russian prompts in each set are included in its total. Treat differences on small samples as exploratory.

**Quality checks** · Trimmed visible text hashes, token counts and finish reasons matched on 16/16 shared requests across all four modes, including four controls. DFlash2 Q4_K_M and MTP also matched on all 24 shared requests. Hidden reasoning was outside the comparison. Two five-task Hermes runs with DFlash2 each passed 5/5. These checks cover a limited sample. We saw no established speedup in whole-agent wall time.

Run `python3 summarize.py` to recompute both tables from the anonymized timings. Match short prompts between the two CSV files by mode, suite and index. In the prefill file, `check` is the fourth control and `hermes` uses the run number as its index. The original prompts, responses and agent workspaces are private. Exact workload replay requires those inputs.

## Try it on a separate build

Use a fresh unpacked [v0.45.0 source archive](https://github.com/gufo-org/gufo/archive/refs/tags/v0.45.0.tar.gz) at commit `3b440f2445c2901626220821dc0f0ebb7b6a52c1`. The following is the focused Nix build used on gfx1151. It assumes Git, GNU sed, Nix with flakes and a working AMD GPU setup. Run from this patch directory, with the unpacked source alongside it.

```bash
set -eu
patch_file="$PWD/gufo-dacan.patch"
cd ../gufo-0.45.0
test "$(cat version.txt)" = 0.45.0
git apply --check --whitespace=error "$patch_file"
git apply "$patch_file"
grep -q 'default = base;' flake.nix
sed -i 's/default = base;/default = base.override { iron = null; loomRuntime = null; extensionsFromLock = true; gpuTargets = [ "gfx1151" ]; };/' flake.nix
echo '{"schema":1,"extensions":["qwen38_flash_next","qwen4_35b_a3b"]}' > extensions.lock
cp src/models/deepseek41flash/LICENSE.ds4 licenses/LICENSE.ds4
nix --extra-experimental-features "nix-command flakes" build --no-write-lock-file .#default
result/bin/gufo diagnose --section extensions --json
```

The two extensions share the model identification path. The license copy satisfies packaging for this reduced build. Use the resulting binary from the same directory. Supply both DACAN shards and your own drafter weights. Set `WEIGHTS` to a directory containing the files named below.

```bash
export GUFO_NV_WMMA=1 GUFO_NV_SLOPE=120 GUFO_NV_STRIPES=8 GUFO_NV_PANEL=7 GUFO_NV_TILE=0 GUFO_NV_ARITH=3 GUFO_NV_OPT=7
result/bin/gufo serve llm --host 127.0.0.1 --port 8084 --context 262144 \
  --served-model-name test \
  --model "$WEIGHTS/Qwen4-35B-A3B-Swift-NVFP4-Q8_0-00001-of-00002.gguf" \
  --speculative dflash2 --dflash-model "$WEIGHTS/qwen4-dflash2-Q4_K_M.gguf"
```

The tested t19 fast path requires the settings above. Use one GPU without LoRA or tensor parallelism. MTP was measured on t12 only. For MTP replace the final line with `--speculative mtp --mtp-model "$WEIGHTS/mtp-Qwen4-35B-A3B-Q8_0.gguf"`. This was a separate Qwen4 ABL GGUF. The bundled DACAN binary drafter was never tested. For direct generation use `--speculative off`. Stop the test server to return to your original binary.

## Thank you

Thanks to **[u/fedeizzo](https://www.reddit.com/user/fedeizzo/)** and the **[Gufo contributors](https://github.com/gufo-org/gufo)** for the engine and the Christmas release that inspired this experiment. This independent community project carries the [upstream MIT license](LICENSE). We distribute source changes and measurements only. Model weights remain with their respective authors.

Happy New Year, Strix Halo community! 🎄
