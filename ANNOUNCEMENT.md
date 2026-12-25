# 🎁 A New Year’s gift for Strix Halo — DACAN NVFP4 on Gufo, 152.6 tok/s on mixed prompts

Hi r/StrixHalo 👋

After [u/fedeizzo’s Christmas post](https://www.reddit.com/r/StrixHalo/comments/1yswxq9/a_christmas_gift_from_the_gufos_team_a_new_big/) we spent the holidays trying to get one more model running on our APU. Here’s our small gift back to the community.

We added a path for **Qwen4 35B-A3B DACAN** with NVFP4 experts to Gufo 0.45.0. On a Ryzen AI Max+ PRO 495 with 128 GB, the same patched build went from **74.15 tok/s** with direct generation to **152.63 tok/s** with DFlash2 Q4_K_M across 12 mixed prompts. With high reasoning on a different set of eight prompts we saw **144.62 tok/s**.

How fast does it read the prompt? DFlash2 Q4_K_M reached **3,689.4 input tok/s** on a 1,572-token repeated-number control. On two uncached 3,365-token Hermes requests, prefill reached **3,681.0 and 3,580.3 tok/s**. The first token arrived in 919 and 945 ms.

For perspective, our earlier Gufo 0.45.0 build ran Swift Q8_0 at **111.97 tok/s** on the same mixed set, or **116.12** on a repeat. DACAN on that earlier build reached **143.64 tok/s**. Swift led on the 1,572-token prefill control at **3,994.8 tok/s**, though it missed the final-number question in both runs. We used the same APU and DFlash2 Q4_K_M throughout this comparison.

The fun part was switching drafters. MTP Q8 won on the Russian subset, 108.12 vs 94.03 tok/s with reasoning off. Only two Russian prompts per set, so we’d love to hear what happens on other languages and longer inputs.

![Throughput by drafter and workload](results.svg)

We timed sequential API requests end to end. Four modes matched on visible text, lengths and finish reasons across 16 shared requests. The mixed runs hit their 384-token cap. This is an independent experiment on one machine.

[Patch, build notes and timing data](https://github.com/Dreika99/Gufo-DACAN-NVFP4)

Thank you, **u/fedeizzo and the [Gufo team](https://github.com/gufo-org/gufo)**, for making this possible. Happy New Year! 🎄
