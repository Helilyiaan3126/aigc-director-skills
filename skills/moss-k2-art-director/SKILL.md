---
name: moss-k2-art-director
description: Design prompts and execute two-stage artistic image pipelines using MOSS-Image (OpenMOSS 5B) + Krea 2 on local 16GB VRAM ComfyUI. Use when generating art-styled scenes, picture-book / gouache / watercolor / dark-brush illustrations, legible Chinese or bilingual signage and layout boxes, 2D anime combat keyframes (feeding MiniMax H3 FL2VA), or Krea-2 style-reference scene extensions. Complements write-h3-storyboard-prompt and h3-2d-action-master rather than duplicating 4-slot portrait cropping rules.
---

# MOSS-Image + Krea 2 Artistic Image Director

Build high-craft artistic stills in two complementary passes or locked style transfer:
1. **MOSS-Image Stage 1** locks Chinese/bilingual typography, complex spatial layout, and narrative fidelity (`8–10 s` at ~1.2 MP on 16GB GPU).
2. **Krea 2 Stage 2 Relay (`denoise 0.25–0.32`)** strips MOSS SFT smoothness/striping and applies genuine watercolor, retro anime cel, ink brush, or tactile film patina without breaking text or structure (`14–16 s`).

- For 4-slot H3 Ref2VA reference cropping and camera-angle slicing rules, follow [write-h3-storyboard-prompt](../write-h3-storyboard-prompt/SKILL.md) (or an optional external studio framing skill such as `h3-asset-image-director` if installed).
- When feeding opening combat keyframes into 2D anime FL2VA video generation, pair directly with [h3-2d-action-master](../h3-2d-action-master/SKILL.md).

---

## Route Selection

| Creative Goal | Recommended Pipeline | Exact Reference |
| :--- | :--- | :--- |
| **Scene + crisp Chinese signage / complex layout** (`青石书店`, `南街茶社`, neon street) | MOSS-SFT (`DeBand L37-41` + `4step_v2.0`, 6 steps) -> `/free` -> Krea 2 Clean (`d=0.25`) or SoftWatercolor (`d=0.32`) | [moss-k2-workflows.md](references/moss-k2-workflows.md) Sec. 1–2 |
| **2D Sakuga combat keyframe for MiniMax H3 FL2VA** | MOSS-SFT (`DeBand` + `4step_v2.0` + `MOSS-Image-Anime-LoRA-ComfyUI 0.85`) -> `/free` -> K2 `krea2_retroanime` (`d=0.30`) or `darkbrush` (`d=0.32`) | [moss-k2-workflows.md](references/moss-k2-workflows.md) Sec. 3 |
| **Existing project style extension / new scene in matching look** | Single-pass `krea2_turbo_int8_convrot` + `krea2_style_reference` (`strength 1.0`, `TextEncodeQwenImageEditPlus`) | [moss-k2-workflows.md](references/moss-k2-workflows.md) Sec. 4 |
| **Max MOSS native detail without distilled LoRA** (30–50 steps, slower) | `moss_image_sft_int8_convrot` + `DeBand L37-41`, `CFG 3.0`, `SkipLayerGuidanceDiTSimple(single_layers="22")`, `euler/sgm_uniform` | [moss-k2-workflows.md](references/moss-k2-workflows.md) Sec. 1 |

---

## Non-Negotiable Execution Rules

1. **16GB VRAM / 32GB RAM Serial Switch**: MOSS uses `qwen3.5_9b_int8_convrot.safetensors` (`moss_image`, 9.3 GiB); Krea 2 uses `qwen3vl_4b_int8_convrot.safetensors` (`krea2`, 4.6 GiB) + `12.9 GiB` DiT. Call `POST ${COMFYUI_URL}/free` (default `http://127.0.0.1:8188/free`, body `{"unload_models": true, "free_memory": true}`) before switching between MOSS and Krea 2.
2. **Exact Native ComfyUI Loaders & Latents**:
   - MOSS uses `EmptyFlux2LatentImage` (multiples of `16`), `VAELoader("flux2-vae.safetensors")`, `CLIPLoader(type="moss_image")`. Keep `steps=4` at `<=1024²` or `steps=6` around `896x1344` / `1344x768` when using `moss_image_sft_4step_v2.0.safetensors` at `CFG=1.0`, `euler/simple`.
   - Never stack `moss_image_sft_4step_v2.0` LoRA onto `moss_image_sft_turbo_int8_convrot` (double distillation degrades output).
   - Krea 2 Stage 2 uses `VAELoader("qwen_image_vae.safetensors")`, `CLIPLoader(type="krea2")`, `steps=8`, `CFG=1.0`, `euler/simple`.
3. **Preserve Text Through Stage 2**: Keep Stage 2 `denoise <= 0.28` when Chinese characters occupy small signage boxes, or `0.30–0.32` when headlines are bold and tactile painterly texture (`krea2_softwatercolor` / `krea2_retroanime` / `krea2_darkbrush`) is the primary goal.
4. **H3-Safe Keyframe Composition (When Feeding Line A FL2VA)**: Frame opponents in clear **3/4 side battle-readiness stances** with clean silhouette gap across the frame (avoid static front-facing T-pose), isolate left vs right weapon spark colors (`cyan-white` vs `amber-gold`), and verify exact weapon count before sending to video.
5. **Single Positive Decisions**: Write concrete architectural materials, weather, signage quotes (e.g. `"青石书店"`), and lighting color temperature directly; avoid alternative branches (`"A or B"`).
