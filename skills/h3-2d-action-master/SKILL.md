---
name: h3-2d-action-master
description: Configure and prompt local MiniMax H3 2D anime animation and high-tempo combat workflows (FL2VA 2D Sakuga, Ref2VA CombatBoost + ActionGraft + SemanticBridge, and 2K RelayVSR upscaling) on 16GB VRAM ComfyUI to match or exceed Seedance 2.0/2.5 dynamic impact. Use when configuring H3 2D/action LoRAs (MiniMax_H3_Anime_2D_Style_v1, wushu_h3_v8, H3_Combat_V2, H3_ActionGraft_v1, H3_Ref2V_Anime_Slider_v1), selecting samplers or seamless anime VAE, fixing high-res LoRA blackout or slow-motion bugs, or structuring 5s/10s 2D fight prompts from keyframes or 4-slot refs. Pairs with moss-k2-art-director for opening keyframe art, write-h3-storyboard-prompt for reference cropping, and run-minimax-h3-profile-pipeline for profile compilation.
---

# MiniMax H3 · 2D Sakuga & High-Tempo Action Master

Bridge MiniMax H3's native 24fps temporal kinematics and open-source LoRA stacks (`Anime2D`, `WushuV8`, `H3_ActionGraft_v1`, `H3_Combat_V2`, `H3_Ref2V_Anime_Slider_v1`, `BUNNY V2 SemanticBridge`) to hit Seedance-grade strike velocity and clean theatrical 2D linework on single-GPU 16GB hardware.

- **Keyframes & art assets**: Generate clean 3/4 battle-readiness opening frames first via [moss-k2-art-director](../moss-k2-art-director/SKILL.md).
- **Storyboard guards & profile execution**: Pair with [write-h3-storyboard-prompt](../write-h3-storyboard-prompt/SKILL.md) for 4-slot reference cropping and [run-minimax-h3-profile-pipeline](../run-minimax-h3-profile-pipeline/SKILL.md) for read-only profile dispatch (optionally delegating melee choreography archetypes to external skills such as `h3-combat-director` / `h3-asset-image-director` if installed in your workspace).

---

## Workflow Path Selector (`${H3_WORKFLOWS_DIR}/h3-2d-combat/`)

| Goal & Input Assets | Recommended Local Stack | Sampler & VAE Rules | Timing (`124f / 5.17s`) |
| :--- | :--- | :--- | :---: |
| **2D Anime / Sakuga FL2VA from Keyframe** (Recommended Flagship) | `minimax_h3_fl2va_pruned_int8_convrot` + `fl2v_turbo_8step (1.0)` + `MiniMax_H3_Anime_2D_Style_v1` + `wushu_h3_v8_5000step` + `Motion_Repair_V2` (`480p`: `0.85/0.60/0.50`; **`768p`: calibrated `0.55/0.35/0.35`**) + `MiniMaxH3SigmaShift(12.0, 3.0)` | `euler / simple`, `8 steps`; prompt MUST start with **`2danime`**; **stock `fp16` VAE at `768p`** (`dully` seamless VAE optional at `480p`) | `75 s` (`480p`), **`201 s` (`768p`)** |
| **Ref2VA Character Combat Boost (4-Slot Identity Lock)** | `Cobijada` + `ref2v_turbo_8step_768p (1.0)` + `H3_Combat_V2 (0.65)` + `H3_ActionGraft_v1 (0.55)` + `Motion_Repair_V2 (0.45)` + `H3KitSemanticBridge(BUNNY V2, alpha=0.10)` (add `H3_Ref2V_Anime_Slider_v1 (0.85)` for crisp semi-anime opening limbs) | **`res_multistep / simple`** (or `euler / beta`) **mandatory for `H3_Combat_V2`**; `ref_image_size="match"` | `96 s` (`480p`), **`249 s` (`768p`)** |
| **Audio-Preserving 2K Final Master** | `03_H3_RelayVSR_2K_Upscale.api.json` (`RelayVSR x2 int8` + `ImageScale 2560x1440` + `CreateVideo audio=["2",1]`) | Call `POST /free` before switching from H3 to RelayVSR; `SaveVideo` filter `"type": "output"` | **`45 s`** |

Detailed compatibility tables, LoRA conflict rules, `踩坑.json` 2D pitfall guards, and 5-shot 10s prompt blueprints live in [sakuga-and-actiongraft.md](references/sakuga-and-actiongraft.md).

---

## Six Iron Rules (Empirically Verified on 16GB VRAM)

1. **Respect the `1344x768` Non-Turbo LoRA Ceiling**: At `864x480`, heavy LoRAs (`Anime2D 0.85 + WushuV8 0.60 + MotionRepairV2 0.50`) hold scenery; at **`1344x768`**, cap stacked non-turbo LoRA sum near `<= 1.25` (`0.55 / 0.35 / 0.35`) with stock `minimax_h3_video_vae_fp16.safetensors` and keep illuminated background cues intact—otherwise night scenes collapse into black void after Frame 1.
2. **Avoid Dark Contrast Blackout Phrases in High-Res Night FL2VA**: Replace `"black-and-white contrast impact flash frame"` with bright directional spark/environment lighting cues (`"crisp bright cyan-white steel clash sparks illuminating the wet blue-lit palace rooftop tiles and storm clouds clearly throughout every frame"`).
3. **`H3_ActionGraft_v1` Conflict Guard**: Apply `H3_ActionGraft_v1` (`0.55–0.70`) ONLY onto `Cobijada` or base Ref2VA checkpoints—never stack it onto `Singularity v2` or `PRISM` merges.
4. **`H3_Combat_V2` & `H3_speed_slider_1.1` Rules**: `H3_Combat_V2` requires `res_multistep / simple` (or `euler / beta`). Whenever `H3_speed_slider_1.1` is loaded, exclude all slow-motion phrasing (`慢动作`, `slow motion`, `slowmo`).
5. **Anti-Cutout & Anti-Color-Bleed Writing**: Never write static deadlocks (`locked in blade deadlock`)—keep continuous torso/weight shifts every second. Give opposing fighters distinct full-phrase color tags (`cyan-white electrical sparks` vs `amber-gold embers`) at equal mention counts to prevent aura color bleed.
6. **3/4 Combat Stance Keys + Directional Anchor**: Append `His/Her pose and facing direction always follow the action and opponent, never the standing pose of <Picture n>` to every `<Subject>`, and re-declare `on the left` / `on the right` after any close-up to block 180-degree flips.
