# MiniMax H3 2D Sakuga, ActionGraft & Calibration Reference

> Synthesized from local RTX 4070 Ti SUPER (16 GB VRAM) A/B evaluations, `huangserva/h3-fight` (438 blocks + `踩坑.json`), `indhic-ai/H3-Singularity-ActionGraft`, `akhaliq/MiniMax-H3-Anime-2D-Style-LoRA`, and `Work-Fisher` wuxia pipelines.

---

## 1. Local LoRA & VAE Inventory Compatibility Matrix

All listed `.safetensors` LoRAs have been audited via header inspection (`has_adaln = False`), meaning clean patching onto pruned `int8_convrot` DiTs without AdaLN tensor mismatches:

| Weight Filename (`${H3_MODELS_DIR}/`) | Task Mode | Trigger / Optimal Range | Role & Caveats |
| :--- | :---: | :--- | :--- |
| `MiniMax_H3_Anime_2D_Style_v1.safetensors` | FL2VA | `2danime` at prompt top; `0.55` (768p) / `0.85` (480p) | Shifts rendering to flat cel anime while keeping H3 motion kinematics. Pair with `wushu_h3_v8` for crisp strike snap. |
| `wushu_h3_v8_5000step.safetensors` | FL2VA | No trigger; `0.35` (768p) / `0.50–0.60` (480p) | High-velocity martial-arts motion prior (rank 32). Keep `<=0.40` at 768p to avoid smear/exposure drift. |
| `MiniMax-H3-I2V-Anime-Motion-LoRA-1400.safetensors` | FL2VA | `Anime-Motion`; `0.50–0.75` | Lightweight `attn.out_proj` anime motion exaggeration adapter. |
| `minimax-h3-rough-2d-cartoon-illustration-1200.safetensors` | FL2VA | `rough 2D cartoon illustration`; `0.70–0.85` | Sketchbook/genga raw pencil energy; swap in place of `Anime_2D_Style_v1` for loose indie style. |
| `H3_i2v_General_AnimateDiff_FLF_768.safetensors` | FL2VA | No trigger; `0.50–0.70` | First-last-frame keyframed 2D interpolation smoothing. |
| `H3_ActionGraft_v1.safetensors` | Ref2VA | No trigger; `0.55` | SVD rank-16 Singularity V2 delta (+40–55% strike velocity) **for `Cobijada`/base ONLY — never stack on `Singularity v2`**. |
| `H3_Combat_V2.safetensors` | Ref2VA | No trigger; `0.50–0.65` | Melee combat choreography base. **Must use `res_multistep / simple` or `euler / beta`**. |
| `H3_Ref2V_Anime_Slider_v1.safetensors` | Ref2VA | No trigger; `0.75–0.85` | Ref2VA rank-8 2D stylizer; verified to sharpen early frames (0–2s) limb anatomy under fast `ActionGraft` sprints. |
| `Motion_Repair_V2.safetensors` | Both | No trigger; `0.35` (768p FL2VA) / `0.45–0.60` | Suppresses broken limb artifacts in fast turns. |
| `H3_Fight_Flow_V2.safetensors` / `wushu_h3_r2v_v7_2000.safetensors` | Ref2VA | No trigger; `0.50–0.65` | Alternative Ref2VA fight interaction / wushu adapters (`V2` fixes `V1` OPSD). |
| `minimax_h3_video_vae_dully_seamless_v1_int8convrot.safetensors` | Decode | Drop-in `VAELoader` | Eliminates 16×16 / 256×256 anime grid & red skin flush at 480p; prefer stock `minimax_h3_video_vae_fp16.safetensors` at dark 768p until fp16 dully is calibrated. |

---

## 2. Calibrated Multi-Beat Prompt Architecture (5s 124f & 10s 243f)

MiniMax H3 enforces the **24 fps `17k + 5` grid** (`124` frames = 5.17s; `243` frames = 10.13s).

### A. 10-Second 5-Shot Combat Rhythm (`huangserva/h3-fight` Standard)
Instead of the outdated 6-shot / 15s layout (which crowds `[Shot 5]` & `[Shot 6]` into 1-second fragments on a 10s H3 clip), pack **5 cleanly timed shots into `243` frames**:
- `[00:00.000]` **Shot 1 (2.0s)**: Explosive burst from opening frame, 2 complete offense->block->reaction exchanges.
- `[00:02.000]` **Shot 2 (2.5s)**: Tight circling waist-height orbit or position switch; weapon-specific clashes (blade lock, sweep, vault) instead of generic energy blasts.
- `[00:04.500]` **Shot 3 (2.0s)**: Turning-point combat beat (disarm, armor break, aerial launch) on opposing side.
- `[00:06.500]` **Shot 4 (1.0s)**: Rapid 360° orbit -> **over-the-shoulder facial close-up** (`eyes locked strictly on opponent`, max 1 crisp dialogue `<d>[Japanese] ...</d>` or breathing reaction; zero camera stare).
- `[00:07.500]` **Shot 5 (2.5s+)**: Finishing blow + airborne / knockback consequence + dust-settling aftermath hold (re-state `<Subject 1> on the left, <Subject 4> on the right` if cutting back to wide).

### B. Anti-Failure Checklist (Derived from `踩坑.json` + Local Renders)
- **Zero Static Standoff**: Never leave characters motionless while clouds/background move ("paper cutout bug"); animate hair, cloth inertia, foot pivot splash, or shoulder turn inside `[Shot 1]`.
- **Single-Weapon Count Lock**: Explicitly declare weapon count (`wielding one single katana`, `never holding two swords`) in `subject_definitions`, consistent with the input keyframe.
- **Dark Scene Light Protection at 768p**: Always name illuminated environmental anchors inside `[Shot 1]`–`[Shot 3]` (`"warm lit temple windows, rain-slicked sky reflections, and bright cyan-white steel clash sparks keeping rooftop architecture clearly readable"`) and avoid pure black-and-white flash wording at 768p.
- **No Unwanted Water/Reverb Terms in Audio**: Only write `"rushing rain"`/`"wet tile splashes"` when the shot actually contains rain; use dry Foley (`sharp steel ring, sand grit skid, cloth snap, breath exhale, zero background music`) on dry stages.
- **Keep `H3KitSemanticBridge` After Reference Node**: Wire `MiniMaxH3ReferenceToVideo` -> `H3KitSemanticBridge(BUNNY_H3_ActionLogic_Bridge_V2.safetensors, alpha=0.10, per_token)` -> `BasicGuider`.

---

## 3. Honest Benchmark Verdict vs Seedance 2.0/2.5 ("SD2")

1. **Where Tuned Local H3 Matches or Exceeds SD2**:
   - **Audio-Visual Synchronization**: Native 32kHz stereo SFX + speech generated in the same forward pass (`24fps` 124f) matches impact frames seamlessly.
   - **Prompt Control & Choreography Density**: 6-section English timing + `ActionGraft` / `WushuV8` eliminates floaty slow-mo while supporting rapid 360° orbits and complex weapon interactions.
   - **MOSS+K2 Keyframe -> H3 FL2VA -> RelayVSR 2K** produces crisp `2560x1440` theatrical anime sequences (~4 min total on 16GB local VRAM) with high style adherence to Opening Keyframe.
2. **Where Local 16GB H3 Still Trails Cloud SD2**:
   - At `480p`/`768p` under 8-step turbo distillation, ultra-fast wide kicks/spins (`ActionGraft`) occasionally trade limb crispness mid-frame for motion smear unless stabilized by `AnimeSlider`/`Motion_Repair_V2` or two-pass SelfLift refinement.
   - Multi-character face identity in fast distant 1vN exchanges still benefits from keeping clips to 1v1 clear silhouettes and `3/4` keyframed openings.
