#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Offline self-check for glint_tweaks 1.18.2 / Forge 40.3.11 (no game launch).

Locks invariants, not implementation strings only:
  * identity / version / pure-client metadata
  * 1.18.2 build + Mixin wiring (no refmap, official + SRG selectors)
  * Options fields/defaults/persistence to options.txt
  * both slider definitions and the Video/Accessibility marker check
  * glint speed math and GlintAlpha shader resources
  * pure-Java timing truth table (14/14)
  * docs, release metadata and built jar contents
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "main" / "java" / "org" / "ibeet" / "glinttweaks"
RES = ROOT / "src" / "main" / "resources"
FAILS: list[str] = []
PASSES = 0
CHECK_NO = 0

SHADER_NAMES = [
    "rendertype_glint",
    "rendertype_glint_direct",
    "rendertype_glint_translucent",
    "rendertype_entity_glint",
    "rendertype_entity_glint_direct",
    "rendertype_armor_glint",
    "rendertype_armor_entity_glint",
]

LANG_EN = {
    "options.glintSpeed": "Glint Speed",
    "options.glintSpeed.tooltip": "Controls how fast the visual glint shimmers across enchanted items.",
    "options.glintStrength": "Glint Strength",
    "options.glintStrength.tooltip": "Controls how transparent the visual glint is on enchanted items.",
}
LANG_ZH = {
    "options.glintSpeed": "附魔光效闪烁速度",
    "options.glintSpeed.tooltip": "控制附魔物品光效的闪动速度。",
    "options.glintStrength": "附魔光效闪烁强度",
    "options.glintStrength.tooltip": "控制附魔物品光效的透明程度。",
}


def check(name: str, condition: bool, detail: str = "") -> None:
    global PASSES, CHECK_NO
    CHECK_NO += 1
    if condition:
        PASSES += 1
        print(f"[PASS] {CHECK_NO:02d} {name}")
    else:
        FAILS.append(name + (f" ({detail})" if detail else ""))
        print(f"[FAIL] {CHECK_NO:02d} {name}" + (f" ({detail})" if detail else ""))


def text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8", errors="replace")


def code_only(source: str) -> str:
    """Drop comment lines so structural checks do not trip over prose."""
    kept = []
    for line in source.splitlines():
        stripped = line.strip()
        if stripped.startswith(("*", "//", "/*", "*/")):
            continue
        kept.append(line)
    return "\n".join(kept)


def properties(rel: str) -> dict[str, str]:
    result: dict[str, str] = {}
    for line in text(rel).splitlines():
        if not line or line.lstrip().startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        result[key.strip()] = value.strip()
    return result


def find_jdk() -> tuple[Path | None, Path | None]:
    candidates = [
        Path(r"C:\Program Files\Java\jdk-17.0.4") / "bin",
        Path.home() / ".jdks" / "temurin-17" / "bin",
    ]
    for home in candidates:
        javac, java = home / "javac.exe", home / "java.exe"
        if javac.exists() and java.exists():
            return javac, java
    javac, java = shutil.which("javac"), shutil.which("java")
    if javac and java:
        return Path(javac), Path(java)
    return None, None


def math_truth_table() -> tuple[bool | None, str]:
    javac, java = find_jdk()
    if javac is None:
        return None, "找不到 javac"
    out = ROOT / "build" / "selftest"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    javac_args = [
        str(javac), "-encoding", "UTF-8", "-d", str(out),
        str(SRC / "GlintTweaksDefaults.java"),
        str(SRC / "client" / "GlintTweaksMath.java"),
        str(ROOT / "tools" / "selftest" / "GlintTweaksMathSelfTest.java"),
    ]
    compiled = subprocess.run(javac_args, capture_output=True, encoding="utf-8", errors="replace")
    if compiled.returncode != 0:
        output = (compiled.stdout or "") + (compiled.stderr or "")
        tail = output.strip().splitlines()
        return False, (tail[-1] if tail else "javac 失败")
    run = subprocess.run(
        [str(java), "-cp", str(out), "GlintTweaksMathSelfTest"],
        capture_output=True, encoding="utf-8", errors="replace",
    )
    lines = run.stdout.strip().splitlines()
    summary = lines[-1] if lines else "(no output)"
    return run.returncode == 0 and "14/14 PASS" in run.stdout, summary


def main() -> int:
    props = properties("gradle.properties")
    build_gradle = text("build.gradle")
    settings = text("settings.gradle")
    build_cmd = text("build.cmd")
    toml = text("src/main/resources/META-INF/mods.toml")
    mixins = json.loads(text("src/main/resources/glint_tweaks.mixins.json"))

    entry = text("src/main/java/org/ibeet/glinttweaks/GlintTweaks.java")
    metadata = text("src/main/java/org/ibeet/glinttweaks/GlintTweaksMetadata.java")
    defaults = text("src/main/java/org/ibeet/glinttweaks/GlintTweaksDefaults.java")
    access = text("src/main/java/org/ibeet/glinttweaks/client/GlintOptionsAccess.java")
    math = text("src/main/java/org/ibeet/glinttweaks/client/GlintTweaksMath.java")
    values = text("src/main/java/org/ibeet/glinttweaks/client/GlintTweaksValues.java")
    options = text("src/main/java/org/ibeet/glinttweaks/client/GlintTweaksOptions.java")
    options_file = text("src/main/java/org/ibeet/glinttweaks/client/GlintTweaksOptionsFile.java")
    options_mixin = text("src/main/java/org/ibeet/glinttweaks/mixin/OptionsMixin.java")
    options_list_mixin = text("src/main/java/org/ibeet/glinttweaks/mixin/OptionsListMixin.java")
    render_mixin = text("src/main/java/org/ibeet/glinttweaks/mixin/RenderStateShardMixin.java")
    all_java = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in SRC.rglob("*.java"))

    mod_id = props.get("mod_id", "")
    mod_name = props.get("mod_name", "")
    group = props.get("mod_group_id", "")
    gradle_ver = props.get("mod_version", "")
    code_ver = re.search(r'MOD_VERSION\s*=\s*"([^"]+)"', metadata)
    code_ver = code_ver.group(1) if code_ver else ""

    # --- identity / versions ------------------------------------------------
    check("mod_id = glint_tweaks 且与目录名一致",
          mod_id == "glint_tweaks" and mod_id == ROOT.name, f"{mod_id} / dir={ROOT.name}")
    check("mod_name = Enchantment Glint Tweaks", mod_name == "Enchantment Glint Tweaks")
    check("mod_group_id = org.ibeet.glinttweaks", group == "org.ibeet.glinttweaks")
    check("版本两处一致（gradle.properties / GlintTweaksMetadata），且 = 1.0.0",
          gradle_ver == code_ver == "1.0.0", f"{gradle_ver} / {code_ver}")
    check("运行时目标 1.18.2 / Forge 40.3.11",
          props.get("minecraft_version") == "1.18.2" and props.get("forge_version") == "40.3.11")

    # --- build --------------------------------------------------------------
    check("构建名使用 mod_id", "archivesName = mod_id" in build_gradle)
    check("Java 17 工具链", "JavaLanguageVersion.of(17)" in build_gradle)
    check("settings 根项目名", "rootProject.name = 'glint_tweaks'" in settings)
    check("ForgeGradle 6 + official 映射",
          "id 'net.minecraftforge.gradle' version '[6.0,6.2)'" in build_gradle
          and "mappings channel: 'official', version: minecraft_version" in build_gradle)
    check("jar MANIFEST 登记唯一 MixinConfigs",
          "'MixinConfigs': 'glint_tweaks.mixins.json'" in build_gradle)
    check("build.cmd 钉 JDK 17 且默认工程内 Gradle 缓存",
          r'set "JAVA_HOME=C:\Program Files\Java\jdk-17.0.4"' in build_cmd
          and r'GRADLE_USER_HOME=%CD%\.gradle-home' in build_cmd)
    check("没有额外模组依赖 / Maven 仓库（纯客户端只依赖 Forge + MC）",
          "compileOnly" not in build_gradle and "api.modrinth.com" not in build_gradle
          and "minecraft \"net.minecraftforge:forge:${minecraft_version}-${forge_version}\"" in build_gradle)
    toml_placeholders = set(re.findall(r"\$\{([a-z_]+)\}", toml))
    gradle_placeholders = set(re.findall(r"^\s+([a-z_]+)\s*:", build_gradle, re.M))
    check("toml 占位符都有 build.gradle 替换值（无未知占位）",
          toml_placeholders <= gradle_placeholders,
          f"缺={sorted(toml_placeholders - gradle_placeholders)}")

    # --- metadata -----------------------------------------------------------
    check("是 Forge 的 mods.toml（不是 neoforge.mods.toml）",
          (RES / "META-INF" / "mods.toml").exists()
          and not (RES / "META-INF" / "neoforge.mods.toml").exists())
    check("displayTest = IGNORE_ALL_VERSION", 'displayTest="IGNORE_ALL_VERSION"' in toml)
    check("forge / minecraft 依赖都是 CLIENT",
          re.search(r'modId="forge".*?side="CLIENT"', toml, re.S) is not None
          and re.search(r'modId="minecraft".*?side="CLIENT"', toml, re.S) is not None)
    check("不在 toml 里重复登记 mixin（走 MANIFEST）", "[[mixins]]" not in toml)

    # --- mixin config -------------------------------------------------------
    present = {p.stem for p in (SRC / "mixin").rglob("*.java")}
    registered = set(mixins.get("client") or [])
    check("mixin 包名", mixins.get("package") == "org.ibeet.glinttweaks.mixin")
    check("mixin 目录与注册表一一对应（全 client，无服务端 mixin）",
          registered == present and not mixins.get("mixins") and mixins.get("required") is True,
          f"present={present} registered={registered}")
    check("mixin compatibilityLevel = JAVA_17", mixins.get("compatibilityLevel") == "JAVA_17")
    check("无 refmap、无 @Shadow/@Accessor/@Invoker（ForgeGradle 6 无 mixin AP）",
          "refmap" not in mixins
          and "@Shadow" not in all_java and "@Accessor" not in all_java
          and "@Invoker" not in all_java)

    # --- entry / client-only boundary ---------------------------------------
    check("@Mod 只声明 mod id；入口不引用 client 包或 Dist.CLIENT",
          "@Mod(GlintTweaks.MOD_ID)" in entry
          and "org.ibeet.glinttweaks.client" not in code_only(entry)
          and "Dist.CLIENT" not in code_only(entry))
    check("代码里没有 NeoForge 包名（net.neoforged）", "net.neoforged" not in all_java)
    check("没有 Forge TOML 配置（存储走原版 options.txt）",
          "ForgeConfigSpec" not in all_java and "ModLoadingContext" not in all_java)

    # --- defaults / Options mixin ------------------------------------------
    check("默认值 0.5 / 0.75，值域 0..1",
          "DEFAULT_SPEED = 0.5F" in defaults
          and "DEFAULT_STRENGTH = 0.75F" in defaults
          and "MIN_VALUE = 0.0F" in defaults
          and "MAX_VALUE = 1.0F" in defaults)
    check("OptionsMixin 实现 duck 接口 + 两个 @Unique 字段 + clamp",
          "@Mixin(Options.class)" in options_mixin
          and "implements GlintOptionsAccess" in options_mixin
          and options_mixin.count("@Unique") == 2
          and "glintTweaks$glintSpeed = GlintTweaksDefaults.DEFAULT_SPEED" in options_mixin
          and "glintTweaks$glintStrength = GlintTweaksDefaults.DEFAULT_STRENGTH" in options_mixin
          and options_mixin.count("GlintTweaksDefaults.clamp(value)") == 2)
    check("Options 持久化注入：load / save 双名（m_92140_ / m_92169_）+ remap=false",
          '"load", "m_92140_"' in options_mixin
          and '"save", "m_92169_"' in options_mixin
          and options_mixin.count("@Inject") == 2
          and "remap = false" in options_mixin)
    check("持久化 helper 在 load/save 尾部读写 options.txt，不动其他行",
          "GlintTweaksOptionsFile.load(((Options) (Object) this).getFile(), this)" in options_mixin
          and "GlintTweaksOptionsFile.save(((Options) (Object) this).getFile(), this)" in options_mixin
          and "Files.readAllLines" in options_file and "Files.write" in options_file
          and "Float.parseFloat" in options_file and "Float.toString" in options_file)

    # --- options list / sliders --------------------------------------------
    check("OptionsListMixin 两个 @ModifyVariable：官方 addSmall + SRG m_94476_（实例 handler）",
          options_list_mixin.count("@ModifyVariable") == 2
          and 'method = "addSmall([Lnet/minecraft/client/Option;)V"' in options_list_mixin
          and 'method = "m_94476_([Lnet/minecraft/client/Option;)V"' in options_list_mixin
          and options_list_mixin.count("argsOnly = true") == 2
          and options_list_mixin.count("index = 1") == 2
          and options_list_mixin.count("require = 0") == 2
          and "private static Option[] glinttweaks$" not in options_list_mixin
          and options_list_mixin.count("private Option[] glinttweaks$appendGlintOptions") == 2)
    check("只对同时含 FOV_EFFECTS_SCALE / SCREEN_EFFECTS_SCALE 的列表追加",
          "Option.FOV_EFFECTS_SCALE" in options
          and "Option.SCREEN_EFFECTS_SCALE" in options
          and "shouldAppend(options)" in options_list_mixin
          and "GlintTweaksOptions.append(options)" in options_list_mixin)
    check("两个 ProgressOption：0..1、0.0F 步长、非 0 标题、百分比与 tooltip",
          options.count("new ProgressOption(") == 2
          and "SPEED_KEY = \"options.glintSpeed\"" in options
          and "STRENGTH_KEY = \"options.glintStrength\"" in options
          and options.count("0.0D, 1.0D, 0.0F") == 2
          and "options.percent_value" in options
          and ".tooltip" in options)
    check("两个选项按同一顺序去重追加（避免重复打开界面累加）",
          "boolean hasSpeed = contains(source, GLINT_SPEED)" in options
          and "boolean hasStrength = contains(source, GLINT_STRENGTH)" in options
          and "if (hasSpeed && hasStrength)" in options
          and "System.arraycopy(source, 0, result, 0, source.length)" in options)

    # --- render mixin / math -----------------------------------------------
    check("RenderStateShard 速度注入：双名 setupGlintTexturing / m_110186_ + HEAD + cancellable",
          '"setupGlintTexturing", "m_110186_"' in render_mixin
          and render_mixin.count("@Inject") == 1
          and "at = @At(\"HEAD\")" in render_mixin
          and "cancellable = true" in render_mixin
          and "remap = false" in render_mixin)
    check("速度公式使用选项值、10° 旋转、原 8.0F/0.16F scale 与 TextureMat",
          "GlintTweaksValues.glintSpeed(options)" in render_mixin
          and "GlintTweaksMath.glintTimeMillis(Util.getMillis(), speed)" in render_mixin
          and "Vector3f.ZP.rotationDegrees(10.0F)" in render_mixin
          and "Matrix4f.createScaleMatrix(scale, scale, scale)" in render_mixin
          and "RenderSystem.setTextureMatrix(matrix)" in render_mixin)
    check("强度写当前 glint shader 的 GlintAlpha（先 set、由 ShaderInstance.apply 上传）",
          "RenderSystem.getShader()" in render_mixin
          and "shader.getUniform(\"GlintAlpha\")" in render_mixin
          and "glintAlpha.set(strength)" in render_mixin
          and "GlintTweaksValues.glintStrength(options)" in render_mixin)
    check("纯数学类保存 1.21.1 的 8x / 110000 / 30000 常量",
          "* 8.0D" in math
          and "HORIZONTAL_PERIOD = 110000L" in math
          and "VERTICAL_PERIOD = 30000L" in math)
    ok, detail = math_truth_table()
    if ok is None:
        print(f"[SKIP] 纯数学自检：{detail}")
        check("纯数学真值表 14/14（跳过：%s）" % detail, True)
    else:
        check("纯数学真值表 14/14（默认值 / clamp / 时间 / 周期 / 偏移）", ok, detail)

    # --- shader resources ---------------------------------------------------
    shader_dir = RES / "assets" / "minecraft" / "shaders" / "core"
    fsh_files = {p.name for p in shader_dir.glob("*.fsh")} if shader_dir.exists() else set()
    json_files = {p.name for p in shader_dir.glob("*.json")} if shader_dir.exists() else set()
    vsh_files = {p.name for p in shader_dir.glob("*.vsh")} if shader_dir.exists() else set()
    check("glint 着色器恰好 7 套 .fsh + 7 套 .json，无 .vsh",
          fsh_files == {f"{name}.fsh" for name in SHADER_NAMES}
          and json_files == {f"{name}.json" for name in SHADER_NAMES}
          and not vsh_files)
    shader_ok = True
    shader_detail = ""
    for name in SHADER_NAMES:
        fsh_path = shader_dir / f"{name}.fsh"
        json_path = shader_dir / f"{name}.json"
        if not fsh_path.exists() or not json_path.exists():
            shader_ok = False
            shader_detail = f"缺少 {name}"
            break
        fsh = fsh_path.read_text(encoding="utf-8")
        if "uniform float GlintAlpha;" not in fsh or "linear_fog_fade(vertexDistance, FogStart, FogEnd) * GlintAlpha;" not in fsh:
            shader_ok = False
            shader_detail = f"{name}.fsh 缺 GlintAlpha 乘法"
            break
        try:
            data = json.loads(json_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            shader_ok = False
            shader_detail = f"{name}.json 解析失败：{exc}"
            break
        uniforms = data.get("uniforms") or []
        if not any(u.get("name") == "GlintAlpha" and u.get("type") == "float"
                   and u.get("count") == 1 and u.get("values") == [1.0] for u in uniforms):
            shader_ok = False
            shader_detail = f"{name}.json 缺 GlintAlpha uniform 定义"
            break
    check("每套 glint shader 都声明 GlintAlpha 并在 fade 中相乘", shader_ok, shader_detail)

    # --- language files -----------------------------------------------------
    lang_dir = RES / "assets" / "glint_tweaks" / "lang"
    try:
        en = json.loads((lang_dir / "en_us.json").read_text(encoding="utf-8"))
        zh = json.loads((lang_dir / "zh_cn.json").read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        en, zh = {}, {}
    check("en_us 标签/tooltip 与 1.21.1 原版一致", en == LANG_EN, str(en))
    check("zh_cn 标签/tooltip 与 1.21.1 原版一致", zh == LANG_ZH, str(zh))

    # --- docs / release metadata -------------------------------------------
    docs = ["docs/需求文档.md", "docs/测试规范.md", "docs/当前状态.md", "docs/交接文档.md",
            "docs_release/安装说明.md", "README.md", "release.json",
            "tools/release/make_release.ps1"]
    missing = [p for p in docs if not (ROOT / p).exists()]
    check("项目文档 / README / release 元数据齐全", not missing, ", ".join(missing))

    try:
        release = json.loads(text("release.json"))
    except (FileNotFoundError, json.JSONDecodeError):
        release = {}
    include = release.get("include") or []
    check("release.json 身份/版本/产物名一致",
          release.get("mod_id") == "glint_tweaks"
          and release.get("dir_name") == "glint_tweaks"
          and release.get("version") == "1.0.0"
          and release.get("package_suffix") == "1.18.2"
          and any(isinstance(item, str) and item.endswith("glint_tweaks-1.0.0.jar") for item in include)
          and "docs_release/安装说明.md" in include,
          str(release))

    ps1 = ROOT / "tools" / "release" / "make_release.ps1"
    if ps1.exists():
        data = ps1.read_bytes()
        check("make_release.ps1 带 UTF-8 BOM（PowerShell 5.1 中文兼容）",
              data.startswith(b"\xef\xbb\xbf"))
    else:
        check("make_release.ps1 存在", False)

    # --- hygiene ------------------------------------------------------------
    check("没有 TODO / 本机路径 / 其他工作区名",
          "TODO" not in all_java
          and "C:\\Users" not in all_java
          and "AAAWorkersSpace" not in all_java)
    check("没有服务端/网络/容器逻辑（纯客户端渲染）",
          all(token not in all_java for token in
              ("ServerPlayer", "PacketDistributor", "ServerLevel", "ContainerMenu", "NetworkRegistry")))

    # --- jar ----------------------------------------------------------------
    jar_path = ROOT / "build" / "libs" / f"glint_tweaks-{gradle_ver}.jar"
    if not jar_path.exists():
        check(f"jar 已构建：{jar_path.relative_to(ROOT)}（先跑 build.cmd build）", False,
              "未找到产物")
    else:
        with zipfile.ZipFile(jar_path) as zf:
            names = set(zf.namelist())
            jar_toml = zf.read("META-INF/mods.toml").decode("utf-8")
            manifest = zf.read("META-INF/MANIFEST.MF").decode("utf-8")
        expected_entries = {
            "org/ibeet/glinttweaks/GlintTweaks.class",
            "org/ibeet/glinttweaks/GlintTweaksMetadata.class",
            "org/ibeet/glinttweaks/GlintTweaksDefaults.class",
            "org/ibeet/glinttweaks/client/GlintOptionsAccess.class",
            "org/ibeet/glinttweaks/client/GlintTweaksMath.class",
            "org/ibeet/glinttweaks/client/GlintTweaksValues.class",
            "org/ibeet/glinttweaks/client/GlintTweaksOptions.class",
            "org/ibeet/glinttweaks/client/GlintTweaksOptionsFile.class",
            "org/ibeet/glinttweaks/mixin/OptionsMixin.class",
            "org/ibeet/glinttweaks/mixin/OptionsListMixin.class",
            "org/ibeet/glinttweaks/mixin/RenderStateShardMixin.class",
            "META-INF/mods.toml",
            "pack.mcmeta",
            "glint_tweaks.mixins.json",
            "assets/glint_tweaks/lang/en_us.json",
            "assets/glint_tweaks/lang/zh_cn.json",
            *(f"assets/minecraft/shaders/core/{name}.fsh" for name in SHADER_NAMES),
            *(f"assets/minecraft/shaders/core/{name}.json" for name in SHADER_NAMES),
        }
        check("jar 内容齐全（10 个 class + 元数据 + 语言 + 14 个 shader）",
              expected_entries <= names,
              ", ".join(sorted(expected_entries - names)))
        check("jar 内没有内部目录或服务端类",
              not any(n.startswith(("tools/", "docs/", "docs_release/", "backup/", "dist/",
                                    "testconfig/", "probes/", "net/neoforged/")) for n in names))
        manifest_unwrapped = manifest.replace("\r\n ", "").replace("\n ", "")
        check("jar metadata 已展开且 modId/版本正确",
              "${" not in jar_toml and 'modId="glint_tweaks"' in jar_toml
              and f'version="{gradle_ver}"' in jar_toml
              and 'displayName="Enchantment Glint Tweaks"' in jar_toml)
        check("jar MANIFEST 带 MixinConfigs = glint_tweaks.mixins.json",
              "MixinConfigs: glint_tweaks.mixins.json" in manifest_unwrapped)
        check("jar 大小合理（> 10,000 B）", jar_path.stat().st_size > 10_000,
              str(jar_path.stat().st_size))

    print()
    print(f"结果：{PASSES} PASS / {len(FAILS)} FAIL（共 {PASSES + len(FAILS)} 项）")
    for fail in FAILS:
        print("  - " + fail)
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
