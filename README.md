# 小鸥 · 雨中漫步　｜　Sterna Rain Tote

一套可以换包型的帆布袋设计。蓝色 **HELLO** 从袋底探出，小鸥撑着红伞踩在右侧缝上。再往上看，织唛也在看你。

<p align="center">
  <img src="assets/front.png" width="48%" alt="原色帆布袋正面上肩效果，蓝色 HELLO 与右侧缝上的红伞小鸥">
  <img src="assets/campus.png" width="48%" alt="校园行走侧面上肩效果">
</p>

[下载完整设计与技能 ZIP](https://github.com/Sternalanguage/sterna-rain-tote/archive/refs/heads/main.zip) · [打开设计规范](SKILL.md) · [正面印花 SVG](examples/print.svg) · [眼睛原稿 PNG](assets/eyes.png) · [侧标展开 SVG](examples/label.svg)

## 同一套图案，换五种版型

| 竖版切角 | 横版圆角 | 正方形 | 梯形 | 自定义轮廓 |
|:---:|:---:|:---:|:---:|:---:|
| [![竖版](examples/preview.svg)](examples/preview.svg) | [![横版](examples/wide.svg)](examples/wide.svg) | [![方形](examples/square.svg)](examples/square.svg) | [![梯形](examples/taper.svg)](examples/taper.svg) | [![折线轮廓](examples/profile.svg)](examples/profile.svg) |
| 330 × 380 | 410 × 300 | 300 × 300 | 420 收至 300 | [轮廓数据](examples/profile.json) |

尺寸单位为毫米。原版底深 100，两下角各切 50，底边宽 230。预览保留提带和折边，印花稿只包含袋面图形。五个字母都是独立路径，无需装字体。斜边包的小鸥与织唛分别跟随侧缝角度旋转。

## 设计师直接用

下载 ZIP 后，打开 [分层母稿](examples/print.svg)，在 Illustrator 或 Inkscape 中复制并解除外层剪切蒙版，按新轮廓移动字母。用 [独立红伞小鸥](assets/rain.svg) 校正落脚位置。按 [尺寸记录](examples/spec.json) 复核袋口和切角。

| 眼睛原图 | 细纹织唛模拟 | 双面展开 |
|:---:|:---:|:---:|
| [![原稿](assets/eyes.png)](assets/eyes.png) | [![织纹](assets/weave.png)](assets/weave.png) | [![织唛展开](examples/label.svg)](examples/label.svg) |

眼睛图案原封保留。单面外露 25 × 26，图案等比放至 25 × 14.5。展开宽 62、高 26，在中线对折，左右各留 6 缝份。织纹图只供看材质。

## 可选阳光黄织唛

<a href="assets/sunshine.png"><img src="assets/sunshine.png" width="62%" alt="阳光黄织唛的 AI 材质模拟"></a>
<a href="examples/preview-yellow.svg"><img src="examples/preview-yellow.svg" width="25%" alt="阳光黄织唛整包预览"></a>

[官网品牌指南](https://sternalanguage.com/brand)中的 Sunshine Yellow 为 **#FFE48B**。保留原版红标作为默认选项，任意包型都可添加 `--label yellow`。只换底色，眼睛、橙喙和袋面图案保持原样。黄色近景供看质感，打样请用展开稿并核对实物纱线。

[黄标整包](examples/preview-yellow.svg) · [黄标双面展开](examples/label-yellow.svg) · [黄底眼睛 PNG](assets/eyes-yellow.png) · [颜色母稿 SVG](assets/eyes-yellow.svg)

颜色母稿用 SVG 滤镜映射原图红底。为兼容制版软件，展开稿直接嵌入无损 PNG，无需滤镜。

## 在 Codex 中使用

把解压后包含 `SKILL.md` 的目录命名为 `sterna-rain-tote`，放入用户主目录的 `.codex/skills/` 下。也可以直接用 Git 安装。两个方式任选其一，在新会话里使用。

```sh
git clone https://github.com/Sternalanguage/sterna-rain-tote.git "$HOME/.codex/skills/sterna-rain-tote"
```

复制这段给 Codex，把尺寸换成你的包型即可。

> 使用 $sterna-rain-tote，把小鸥雨中漫步放到 410 × 300 mm 横版帆布包上，下角半径 35 mm，提带高 190 mm。保留眼睛原图，检查双脚是否贴缝，给我装配预览、分层印花、侧标展开图和尺寸表。

## 本地生成

在本目录下运行 Python 3.9 或以上版本，无需联网或安装额外依赖。每次指定新的输出目录。

```sh
python scripts/render.py --out proof/original
python scripts/render.py --label yellow --out proof/sunshine
python scripts/render.py --width 410 --height 300 --corner round --cut 35 --out proof/wide
python scripts/render.py --width 420 --bottom-width 300 --height 310 --corner square --out proof/taper
python scripts/render.py --profile examples/profile.json --out proof/custom
python scripts/check.py
```

每次输出 `preview.svg`、`print.svg`、`label.svg` 和 `spec.json`。[更多参数、手工换版和打样检查见技能说明](SKILL.md)。

**打样提示**　上肩图和材质特写是 AI 模拟图。矢量稿根据定稿重绘，按成品可见面定位，未加袋身缝份或印刷出血。生产前请按工厂刀模确认边缘印刷、折底遮挡、提带长度、色样与实际织造精度。

**品牌使用**　资料公开供设计参考与协作。涉及小鸥形象、标识和图案的商业使用，请先取得品牌方授权。
