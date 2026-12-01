# MOSS-Image + Krea 2 Workflows, Verified Benchmarks & Prompt Recipes

> Local benchmark baseline: RTX 4070 Ti SUPER (16 GB VRAM) + 32 GB DDR5 RAM on ComfyUI `${COMFYUI_URL}` (default `http://127.0.0.1:8188`). API JSON workflows reside in `${H3_WORKFLOWS_DIR}/moss-k2/`.

---

## 1. Stage 1 — MOSS-Image SFT Configuration Matrix

| Setup | Diffusion Model + LoRAs | Sampler / CFG / Steps | Measured Latency | Observed Quality Notes |
| :--- | :--- | :--- | :---: | :--- |
| **DeBand + 4-Step LoRA (Recommended Stage 1)** | `moss_image_sft_int8_convrot.safetensors` + `moss_image_sft_banding_fix_L37-41_bf16.safetensors (1.0)` + `moss_image_sft_4step_v2.0.safetensors (1.0)` | `euler / simple`, `CFG 1.0`, `steps=4` (`<=1024²`) or `steps=6` (`>=1.1MP`, e.g. `896x1344`) | **10.01 s** (`896x1344`) | Zero vertical striping, razor-sharp Chinese signage (e.g. `青石书店`, `南街茶社`), natural warm-vs-blue dynamic lighting. |
| **Toxicdog Turbo Single-File** | `moss_image_sft_turbo_int8_convrot.safetensors` (no LoRA) | `euler / simple`, `CFG 1.0`, `steps=8` | **8.03 s** (`896x1344`) | Very fast, strong signage, slightly higher micro-contrast / subtle shadow grid compared to DeBand+4step. |
| **Anime Keyframe Mode** | Stage 1 + `MOSS-Image-Anime-LoRA-ComfyUI.safetensors (0.85)` | Prompt must include natural `anime character` phrasing (trigger `moss_seinen_style` optional); `steps=6` | **10.01 s** (`1344x768`) | Crisp seinen/theatrical composition, rain & blade reflections accurate. |
| **Un-distilled Quality + SLG** | `moss_image_sft_int8_convrot` + `DeBand L37-41 (1.0)` + `SkipLayerGuidanceDiTSimple(single_layers="22")` | `euler / sgm_uniform`, `CFG 3.0`, `steps=30–50` | slower (~45–75 s) | Maximum fine detail without distillation trade-offs; negative prompt optional via empty text. |

### Optional Specialized Nodes
- **Bounding Box Layout**: `MOSSImageLayoutPrompt` compiles `bbox` regions into `abs_centralized` JSON when exact poster zones are needed.
- **Color/Depth Control**: `moss_image_color_depth_control.safetensors` + `MOSSImageControl`.
- **Instruction Editing**: `moss_image_edit_lora_rank_64_bf16.safetensors` + `TextEncodeMOSSImageEdit(edit_format="ai-toolkit")`.

---

## 2. Stage 2 — Krea 2 Artistic Relay (`02b_K2_Detail_Relay_Img2Img_16GB.api.json`)

After Stage 1 finishes and `POST /free` clears VRAM/RAM:
- `UNETLoader`: `krea2_turbo_int8_convrot.safetensors`
- `CLIPLoader`: `qwen3vl_4b_int8_convrot.safetensors` (`type="krea2"`)
- `VAELoader`: `qwen_image_vae.safetensors` -> `VAEEncode` Stage 1 image
- `KSampler`: `euler / simple`, `CFG 1.0`, `steps=8`, `denoise`:
  - `0.25` (no LoRA): strips MOSS synthetic surface sheen, refines stone/brick/skin micro-texture (`16.08 s`).
  - `0.30` + `krea2_retroanime.safetensors (0.80)`: upgrades anime linework and cel-shaded highlights into 90s OVA theatrical quality (`14.04 s`).
  - `0.32` + `krea2_softwatercolor.safetensors (0.75)`: turns urban/rural alleys into warm tactile picture-book gouache while preserving legible 4-character signage (`14.06 s`).
  - `0.32` + `krea2_darkbrush.safetensors (0.75)`: bold expressive ink/oil texture (`14.08 s`).
  - Other compatible artistic LoRAs in `${H3_MODELS_DIR}/loras/`: `krea2_vintagetarot.safetensors`, `krea2_neondrip.safetensors`.

---

## 3. Battle Keyframe Prompt Recipe (Feeding Line A H3)

```text
anime character, two Japanese swordsmen in a wide cinematic 2D anime standoff across a rain-slicked dark tile palace rooftop at storm twilight, viewed in 3/4 side battle-readiness stances spaced cleanly apart across the diagonal frame: on the left, an agile young swordsman in deep indigo hakama facing right, weight crouched forward, single katana drawn low with subtle cold cyan-white electrical sparks trailing from the edge; on the right, a tall gaunt armored rival in tattered crimson haori facing left, single curved odachi held forward with faint warm amber-gold sparks (no second sheathed blade clutter). Clean cel shading, crisp variable-weight ink lines, flying raindrops, wind-whipped garments, clear separation between the two fighters, dramatic storm-lit sky, theatrical Sakuga animation keyframe.
```

---

## 4. Krea 2 Style Reference Lock (`03_K2_StyleRef_Artistic_Lock_16GB.api.json`)

Use when expanding an existing project style bible (example asset: `<PROJECT_ASSETS_DIR>/scenes/scene_01_alley_dusk_v.png`, measured **24.10 s** at `896x1344`):
- Node chain: `UNETLoader("krea2_turbo_int8_convrot")` -> `LoraLoaderModelOnly("krea2_style_reference.safetensors", 1.0)` -> `ModelSamplingFlux(max_shift=1.15, base_shift=0.5, width, height)` -> `TextEncodeQwenImageEditPlus(clip, vae, image1, prompt)` -> `FluxKontextMultiReferenceLatentMethod("index_timestep_zero")` -> `ConditioningZeroOut` -> `CFGGuider(1.0)` -> `SamplerCustomAdvanced(euler, simple, steps=8)`.
- Prompt pattern: Start with `Picture 1` style preservation (`"continuing the exact weathered red-brick wall patina, damp reflective stone pavement, overcast slate-blue dusk sky, and warm amber-and-terracotta picture-book gouache texture of Picture 1, depicting [new subject/camera composition]"`).
