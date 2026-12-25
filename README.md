# 🎁 A New Year’s gift for Strix Halo — DACAN NVFP4 on Gufo

**DACAN on Gufo 0.45.0** · Community patch by Dreika · Linux / ROCm / gfx1151

When [u/fedeizzo shared the Gufo team’s Christmas release](https://www.reddit.com/r/StrixHalo/comments/1yswxq9/a_christmas_gift_from_the_gufos_team_a_new_big/), we had one question. Could the same APU run a Qwen4 model with NVFP4 experts and still get past 150 tokens/s?

**152.63 output tokens/s** across 12 mixed prompts with DFlash2 Q4_K_M. On a separate 1,572-token input, the same setup reached **3,689.4 prefill tokens/s**. MTP took the lead on the two Russian generation prompts in each set.

![Original t12 drafter results and matched t12 comparison. DACAN 152.58 vs Swift Q8_0 117.73 output tokens/s.](results.svg)

[Get the patch](gufo-dacan.patch) · [Inspect the measurements](measurements.csv) · [Upstream release](https://github.com/gufo-org/gufo/releases/tag/v0.45.0) · [Gufo benchmarks](https://gufo.blog/benchmarks)

## DACAN vs Swift Q8_0

**Same t12 binary, same DFlash2 Q4_K_M, same prompts.** We reran both models on one Strix Halo machine, Swift first, then DACAN in a fresh process. For 4,608 output tokens across 12 mixed prompts, DACAN took **30.20 s** and Swift took **39.14 s**. That gives DACAN **29.6% higher throughput** on this run.

| Model on t12 | Mixed output tok/s | High output tok/s | Russian off / high | Prefill tok/s at 1,572 | First token, ms |
|:--|--:|--:|--:|--:|--:|
| DACAN | 152.58 | 144.58 | 93.96 / 104.08 | 3,694.8 | 428.8 |
| Swift Q8_0 | 117.73 | 121.26 | 77.68 / 85.56 | 3,993.7 | 396.9 |

On high reasoning DACAN produced 13,651 tokens in 94.42 s and Swift produced 11,092 in 91.48 s. Different output lengths affect completion time. Swift missed the last-number check on the repeated 1,572-token input while DACAN passed. One check cannot establish general quality.

### How prefill scales

Median server timings across three different random digit sequences per length, same inputs on both models. Each request used high reasoning with a one-token output limit. All input tokens were uncached. These synthetic probes measure processing speed only.

| Input tokens | DACAN tok/s | Swift Q8_0 tok/s | DACAN vs Swift | DACAN first token | Swift first token |
|--:|--:|--:|--:|--:|--:|
| 411 | 2,815.7 | 2,490.0 | +13.1% | 149.7 ms | 168.1 ms |
| 1,563 | 3,666.7 | 3,914.3 | -6.3% | 429.5 ms | 402.3 ms |
| 4,123 | 3,831.0 | 4,305.9 | -11.0% | 1,079.0 ms | 960.3 ms |
| 8,219 | 3,852.3 | 4,364.1 | -11.7% | 2,136.6 ms | 1,886.0 ms |

Run `python3 compare.py` with Python 3.10+ to recompute the [matched results](matched.csv). Both runs used context 262,144, one client, temperature 0, top_k 1 and the environment below. For each model the first four rows are controls, followed by 12 mixed, eight high and 12 prefill probes. The three sweeps use Python's `random.Random(10000 * repeat + size)`, repeat 0–2, sizes 384, 1536, 4096 and 8192 in order. Join `size // 2` draws of `randrange(10)` with spaces and append ` Return just the last digit.` including the leading space. Lengths above include the chat template.

The [older nv4 results](reference.csv) are historical. The drafter comparison and Hermes measurements below come from the original t12 campaign. Small differences between runs are expected.

## What’s in the patch

* GGUF type 40 support for the tested Qwen4 35B-A3B DACAN layout. NVFP4 experts use 36 bytes per 64 values. The model keeps its Q8_0 dense weights.
* Per-expert F32 scales on gate, up and down projections. Gate and up are scaled before SwiGLU.
* ROCm kernels for short routed passes and batched verification, striped work ordering for repeated experts, and an opt-in WMMA path.
* Changes to shared Qwen4 arithmetic and speculative verification to address output divergence between direct and drafted runs.

This is an experimental downstream patch. It touches shared Qwen4 paths. Other models, graphics targets, vision and concurrent serving remain untested. Keep a separate build. Diagnostic trace flags can log sensitive inference details and should stay off during normal use.

## Prefill and time to first token

Prefill measures how fast Gufo processes input. On the first request of two **Hermes** runs with DFlash2 Q4_K_M, Gufo processed all **3,365 input tokens** with zero cache hits. Run 1 reached **3,681.0 tokens/s** with the first token at **919.4 ms**. Run 2 reached **3,580.3 tokens/s** with the first token at **945.1 ms**.

For a comparison across all four modes, we used the same 1,572-token control with a repeated number sequence and a one-token answer. Each mode ran it once. Short prompts show how much input length matters.

| Mode | 1,572 tokens, input tok/s | First token, ms | Short mix, input tok/s | Short high, input tok/s |
|:--|--:|--:|--:|--:|
| DFlash2 Q4_K_M | 3,689.4 | 429.5 | 737.6 | 710.0 |
| DFlash2 Q6_K | 3,685.5 | 429.8 | 738.7 | — |
| MTP Q8_0 | 3,619.7 | 437.6 | 736.3 | 707.1 |
| Direct | 3,747.0 | 422.8 | 741.9 | — |

The first two columns refer to the control. Short columns show the median per-request prefill rate for 12 mixed prompts (48–77 input tokens) and eight high-reasoning prompts (47–76). [Server timings](prefill.csv) include input lengths, cache counts and time to first token. All rows have zero cached tokens. These samples cover inputs up to 3,365 tokens. Small differences between single runs may reflect noise.

## Picking a drafter for generation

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
export GUFO_NV_WMMA=1 GUFO_NV_SLOPE=120 GUFO_NV_STRIPES=8
result/bin/gufo serve llm --host 127.0.0.1 --port 8084 --context 262144 \
  --served-model-name test \
  --model "$WEIGHTS/Qwen4-35B-A3B-Swift-NVFP4-Q8_0-00001-of-00002.gguf" \
  --speculative dflash2 --dflash-model "$WEIGHTS/qwen4-dflash2-Q4_K_M.gguf"
```

For MTP replace the final line with `--speculative mtp --mtp-model "$WEIGHTS/mtp-Qwen4-35B-A3B-Q8_0.gguf"`. This was a separate Qwen4 ABL GGUF. The bundled DACAN binary drafter was never tested. For direct generation use `--speculative off`. Stop the test server to return to your original binary.

## Thank you

Thanks to **[u/fedeizzo](https://www.reddit.com/user/fedeizzo/)** and the **[Gufo contributors](https://github.com/gufo-org/gufo)** for the engine and the Christmas release that inspired this experiment. This independent community project carries the [upstream MIT license](LICENSE). We distribute source changes and measurements only. Model weights remain with their respective authors.

Happy New Year, Strix Halo community! 🎄
