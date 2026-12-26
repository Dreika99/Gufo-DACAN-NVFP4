# 🎁 A New Year’s gift for Strix Halo — DACAN NVFP4 on Gufo, 152.7 tok/s on mixed prompts

Hi r/StrixHalo 👋

After [u/fedeizzo’s Christmas post](https://www.reddit.com/r/StrixHalo/comments/1yswxq9/a_christmas_gift_from_the_gufos_team_a_new_big/) we spent the holidays trying to get one more model running on our APU. Here’s our small gift back to the community.

We added NVFP4 expert support for Qwen4 35B-A3B DACAN to Gufo 0.45.0. With DFlash2 on t19, we measured **152.72 tokens/s** on mixed prompts and **4,427.8 tokens/s** median uncached prefill over 18 inputs of exactly 4,096 tokens. A 40-request replay finished in **65.14 seconds**, down 8.6% from t17. Most of the time savings came from shorter outputs.

![DACAN t19 results](results.svg)

For the earlier head-to-head on a Ryzen AI Max+ PRO 495 with 128 GB we ran DACAN and Swift Q8_0 on the same t17 build with DFlash2 Q4_K_M. With 12 mixed prompts we measured **152.73 vs 117.72 output tokens/s**. With eight high-reasoning prompts the rates were 144.67 and 121.23.

At 8,219 uncached input tokens, median prefill reached **4,419.5 tokens/s** on DACAN and 4,377.4 on Swift across three synthetic digit prompts. Our earlier t12 run reached 3,852.3 on DACAN. We kept the short-batch path and changed how longer batches move between expert projections.

On the earlier t12 build, MTP Q8 led the two Russian prompts with reasoning off at 108.12 vs 94.03 tokens/s for DFlash2. We have not rerun MTP on t17 or t19.

![Gufo t17 throughput and prefill](results-t17.svg)

[Patch, build notes and timing data](https://github.com/Dreika99/Gufo-DACAN-NVFP4)

Thank you, **u/fedeizzo and the [Gufo team](https://github.com/gufo-org/gufo)**, for making this possible. Happy New Year! 🎄
