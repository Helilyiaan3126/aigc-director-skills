---
name: run-minimax-h3-profile-pipeline
description: "按固化只读 profile 跑 MiniMax H3 视频出片：选 profile、校验帧网格与分辨率、绕开引擎编译门禁，不手改 ComfyUI 节点。"
---

# 按固化 Profile 跑 MiniMax H3 出片

**何时用**：每次开新镜头、新分镜或新项目要跑 MiniMax H3 视频生成时。选 profile 是必经步骤，本技能给出选型依据、参数硬约束和已知故障的处置方式。目标是一次编译通过、少重拍，不是现场调节点。

- **前置分镜门禁**：写分镜正文与切参考图前先过 [write-h3-storyboard-prompt](../write-h3-storyboard-prompt/SKILL.md)。
- **2D 动漫动作与关键帧调校**：2D 打斗分支与开场关键帧分别联动 [h3-2d-action-master](../h3-2d-action-master/SKILL.md) 与 [moss-k2-art-director](../moss-k2-art-director/SKILL.md)。

## 核心原则

已实拍验证的生产管线全部封装在 `${H3_ENGINE_ROOT}/profiles/`（配套开源引擎 `minimax-h3-profile-engine`）下的只读 `*.profile.json` 清单里（默认固化 6 套常用视频/超分档位，实时列表以 `GET ${H3_ENGINE_URL}/api/profiles` 为准，默认地址 `http://127.0.0.1:8199`；新增或修改后可调用 `POST /api/profiles/reload` 热加载）。上层项目只提交 profile 名称和业务参数（镜头描述、时长、分辨率档、参考图）。

**绝对不要手改 ComfyUI 节点。** 改一个字段就等于绕开验证过的基线，出问题后无法区分是参数错还是节点错。

## 步骤

1. **读需求，定档**。拿到镜头列表后，逐镜确定：时长、画幅（横/竖/方）、是否需要锁定首帧、是否走 2D 动漫打斗风格、是否要 2K 交付，并用 `GET ${H3_ENGINE_URL}/api/profiles` 确认最新可用清单。
2. **选 profile**（见下表），一镜一个 profile 名，写进项目配置。同一片子里允许不同镜头走不同 profile 混编，前提是各自都在自己的硬约束内。
3. **算帧数和分辨率**，按“硬约束”一节校验，不通过就当场调整，不要提交。
4. **审查 Prompt 文本**，按所选 profile 的 `forbiddenPhrases` / 禁词规则过一遍。
5. **提交生成**，按 profile 内部既定的采样器与步数执行，不做局部覆盖。
6. **超分与交付**：需要 2K 时走 `relayvsr_2k` 单独超分，保留原音轨，不要在生成 profile 里顺手改分辨率为 2K。
7. **验收并留档**：记录 profile 名、帧数、分辨率、单镜耗时。异常样本要记下停在哪一步，便于后面判断是不是已知故障。

## Profile 选型表

| profile | 用途 | 关键参数 |
|---|---|---|
| `local_cobijada_768p` | 本机快速第一基线，先出感觉 | Cobijada Hybrid INT8 + SageAttn + `ref2v_turbo_8step_v1.0(1.0)` + `Motion_Repair_V2(0.6)` + `H3_speed_slider_1.1(1.5)`；`res_multistep/simple` 8 步；24fps；横 `1344x768` / 竖 `768x1344`；`ref_image_size="match"`；最多 4 图互斥绑定 |
| `local_h3_2d_combat_768p` | 本机 768P 2D 动漫动作分支（Ref2VA） | Cobijada Hybrid INT8 + `ref2v_turbo(1.0)` + `Combat_V2(0.65)` + `ActionGraft_v1(0.55)` + `Motion_Repair_V2(0.45)` + `Anime_Slider(0.85)` + `ActionLogic_Bridge_V2`；`res_multistep/simple` 8 步；24fps；横 `1344x768` / 竖 `768x1344` / 方 `1024x1024`；`ref_image_size="match"`；最多 4 图；`uses_speed_slider=false` |
| `cloud_u32_1080p` | 云端高清第二基线，默认 A100/G4 | Cobijada Hybrid INT8 + comfy kitchen attention + `minimax_h3_turbo_v4_step600_ema(1.0)` + `KiSelfLiftH3TST(0.2)` + `BlockSparseAttention(sol-attn, tau=1.3, 0.2~0.9)` + `Motion_Repair_V2(0.25)`；`euler/simple` 10 步 + `H3SigmaRefiner(+1)` + `KiSelfLiftH3Sampler(t=6, lowres_scale=0.5)`；横 `1920x1088` / 竖 `1088x1920`；跑完清显存接 RelayVSR 2K |
| `local_u32_1080p` | 本机 16GB 显存防 OOM | U32 SelfLift + `VAEDecodeTiled(512/64/64/8)` |
| `fl2va_8step` | 首帧必须锁死、画面要对得上参考图的场景 | `minimax_h3_fl2va_pruned_int8` + `fl2v_turbo_8step(1.0)` + `SigmaShift(video=12, audio=3)` + `MiniMaxH3ImageToVideo`；`euler/simple` 8 步 |
| `relayvsr_2k` | 独立 2K 超分交付 | RelayVSR x2 INT8 + Flash VAE x2 转 Lanczos `2560x1440` / `1440x2560`；完整保留原音轨 |

选型口径：
- 首帧锁定是硬需求时直接用 `fl2va_8step`，不要试图用其他 profile 加 LoRA 去逼近。
- 2D 动漫打斗动作（高动态作画/动作移植）优先选 `local_h3_2d_combat_768p`，无需额外禁用慢动作词（`uses_speed_slider=false`）。
- 本机 16GB 上跑 1080p 用 `local_u32_1080p`，不要拿 `cloud_u32_1080p` 的参数在本机硬跑。
- 超分是独立环节，永远单独走 `relayvsr_2k`。
- 想看画面方向先用 `local_cobijada_768p` 低成本试，定了再上高清档。

## 硬约束（违反必然出片失败）

- **帧数必须落在 `17*k+5` 网格上**：24fps 下 5 秒 = 124 帧，8 秒 = 192 帧，合法范围 39 到 362 帧。不是这条网格上的数字，生成必坏。
- **分辨率必须是 32 的倍数**：任何自拟的宽高先做 32 整除校验，除不尽就改到最近的合法值。
- **启用 `H3_speed_slider_1.1` 的 profile（如 `local_cobijada_768p`）里，Prompt 不能出现“慢动作 / slow motion / slow-motion / slowmo”**。这是引擎编译器的硬拦截，不是软性提醒，写了就直接编译失败。需要慢节奏就改用运镜和时长描述来达成。
- **`MiniMaxH3SigmaShift` 的字段名是 `shift_video` / `shift_audio`**，不是 `video_shift` / `audio_shift`。写反了参数不生效，画面和音轨的偏移会跑偏。

## 反模式（踩过坑的结论）

- **不要拿 hybrid 融合基线去叠 `DMAD_4step` LoRA，再用 SelfLift 上采样到 `1600x896`。** 非官方融合底模 + beta 调度 + 总步数 4 + 第 2 步切分低分/放大，结果是塑料脸、网游 CG 假脸、五官漂移、肢体滑步，还会出现重绘和裁切。首帧锁定类场景走 `fl2va_8step` 的官方路径，不要走这条捷径。实测获得认可的对照基线是官方 FL2VA 20 步无 LoRA。
- **8 步档卡在 Larry 节点 AdaLN 数据搬运时，不要打本地 AdaLN 查表复用补丁。** 那个补丁会让 ComfyUI 原生崩溃，且没通过整片测试。正确处置见下一条。
- **不要为了提高单镜速度去覆盖 profile 内的采样器、调度器或步数。** 提速应该换 profile，而不是改字段。

## 故障处置

**8 步档卡住（特征：连续采样都停在 Larry 节点 AdaLN 数据搬运，第二步超过 8 分钟仍未完成）**：
1. 先中断进程，保留日志和卡住的步数记录，不要反复空跑。
2. **关闭动态显存调度**，这是已验证有效的处置，直接重跑即可出片。
3. 不要走本地 AdaLN 复用补丁这条路（见反模式）。
4. 已经产出的精修和超分结果保留复用，不要因为一次卡住就整条重来。

**其他编译失败**：按顺序排查帧网格、32 倍数、Prompt 禁词、`SigmaShift` 字段名，四项都过还失败再考虑换 profile。

## 验收清单

- profile 名称与镜头一一对应，配置里写的是 profile 名而不是节点参数。
- 帧数在 `17*k+5` 网格上，落在 39 到 362 区间。
- 宽高都能被 32 整除，与 profile 的横竖档位一致。
- 启用 `speed_slider` 的镜头，Prompt 无慢动作/慢速字样。
- 首帧锁定镜头走的是 `fl2va_8step`。
- 2K 交付走的是独立的 `relayvsr_2k`，音轨保留完整。
- 单镜耗时与历史实测数量级一致，明显偏离就查显存和卡住点。
