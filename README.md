# 附魔光效调整（Enchantment Glint Tweaks）

| 游戏版本 | 加载器 | 状态 |
|---|---|---|
| 1.18.2 | Forge 40.3.11 | 1.0.0 正式版（离线自检 51/51；本地正式包与 GitHub Release 已出；实机验收来自同代码的 0.1.0 构建，用户确认速度与强度符合预期） |

- 下载走 [GitHub Releases](https://github.com/YicIbeet/glint_tweaks/releases)，当前正式版：
  [`v1.0.0-1.18.2`](https://github.com/YicIbeet/glint_tweaks/releases/tag/v1.0.0-1.18.2)。
- GitHub 仓库：[YicIbeet/glint_tweaks](https://github.com/YicIbeet/glint_tweaks)（默认分支 `1.18.2`）；安装说明：[docs_release/安装说明.md](docs_release/安装说明.md)。

Minecraft **1.18.2 / Forge 40.3.11** 纯客户端模组。把 1.19.4 起原版自带的 `Glint Speed` / `Glint Strength` 两个设置移植到 1.18.2：Video Settings 和 Accessibility Options 各多出两条 0–100% 滑条，值保存在 `options.txt` 的 `glintSpeed` / `glintStrength`。

## 身份

| 项 | 值 |
|---|---|
| 中文名 | 附魔光效调整 |
| 英文显示名 | Enchantment Glint Tweaks |
| `mod_id` | `glint_tweaks` |
| Java 包 | `org.ibeet.glinttweaks` |
| 版本 | `1.0.0` |
| 运行侧 | 纯客户端 |
| 许可 | MIT |

## 选项

两种入口：**Video Settings → 底部** 与 **Accessibility Options → 底部**。滑条显示百分比（0–100%）。

| `options.txt` 键 | 界面标签 | 默认 | 说明 |
|---|---|---|---|
| `glintSpeed` | 附魔光效闪烁速度 | `0.5` | 附魔光效流动速度；`0` 静止，`1.0` 等于 1.18.2 原版 |
| `glintStrength` | 附魔光效闪烁强度 | `0.75` | 附魔光效亮度系数；`1.0` 等于 1.18.2 原版 |

1.21.1 的默认值就是 `0.5 / 0.75`，所以本模组默认把 1.18.2 的光效调得比原来慢一半、淡一些。把两条都设为 100% 即回到 1.18.2 原版观感。

## 实现摘要

- **Options**：`OptionsMixin` 给 `Options` 加两个 `@Unique` 字段和 duck 接口；在 `load()` / `save()` 尾部直接读写 `options.txt` 的两个键。
- **界面**：`GlintTweaksOptions` 定义两条 `ProgressOption`，`OptionsListMixin` 只在同时含 `FOV_EFFECTS_SCALE` / `SCREEN_EFFECTS_SCALE` 的选项列表（正好是 Video 与 Accessibility）追加。
- **速度**：`RenderStateShardMixin` 在 `setupGlintTexturing` 里按 1.21.1 公式 `(long)(millis * speed * 8.0)` 计算 `TextureMat`。
- **强度**：7 套 glint 着色器都加了 `GlintAlpha`；同一注入点在当前 glint 着色器上设置该 uniform，由之后的 `ShaderInstance.apply()` 上传。
- **资源**：`assets/minecraft/shaders/core/` 下只有 7 份 `.fsh` + 7 份 `.json` 覆盖；中文/英文标签在 `assets/glint_tweaks/lang/`。

## 构建与自检

```powershell
cd projects\glint_tweaks
.\build.cmd build
python -X utf8 tools\test_offline.py
```

期望：离线自检 **51/51 PASS**（纯数学 **14/14**）；产物 `build/libs/glint_tweaks-1.0.0.jar`。

发布只走 `tools\release\make_release.ps1`（`release.json` + `docs_release/安装说明.md`）。1.0.0 本地正式包已出并归档到 `正式版模组/glint_tweaks-1.0.0-1.18.2/`；GitHub [YicIbeet/glint_tweaks](https://github.com/YicIbeet/glint_tweaks) 默认分支 `1.18.2`、tag / Release [`v1.0.0-1.18.2`](https://github.com/YicIbeet/glint_tweaks/releases/tag/v1.0.0-1.18.2) 已发布（zip + jar 资产）。

## 文档

- [需求文档](docs/需求文档.md)
- [测试规范](docs/测试规范.md)
- [当前状态](docs/当前状态.md)
- [交接文档](docs/交接文档.md)
- [安装说明](docs_release/安装说明.md)
- [研究记录](../../research/报告/Minecraft-1.18.2-附魔光效速度与强度-1.21.1移植研究.md)

## License

MIT — 见 [LICENSE](LICENSE)。
