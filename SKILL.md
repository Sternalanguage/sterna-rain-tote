---
name: sterna-rain-tote
description: Adapt the Sterna 小鸥「雨中漫步」HELLO canvas tote to a new bag shape or supplier pattern. Use for 帆布包换版、雨伞小鸥排版、眼睛织唛、上肩演示、分层矢量印花及打样定位. Preserves the blue letters, side-seam bird, red umbrella and original eye artwork. Includes editable SVG and a millimetre layout generator.
---

# 小鸥 · 雨中漫步

目标是让人先读到活泼的 HELLO，再发现踩着右侧缝的小鸥和露在外面的眼睛。保留这三个视觉层次，换形状时重新定位各组。

## 先看定稿

- 打开 [正面上肩](assets/front.png) 核对构图，按需查看 [行走侧面](assets/campus.png) 和 [织纹特写](assets/weave.png)。均为模拟效果。尺寸看 [正面印花](examples/print.svg) 和 [定位数据](examples/spec.json)，图形由上肩定稿重绘。
- 保留原色棉帆布、同色提带、亮蓝五个字母、红色伞面和深色手绘线。RGB 预览用蓝 #0075C9、伞红 #EF182B、线 #201C1B。米白来自布料。
- 织唛底色按[品牌指南](https://sternalanguage.com/brand)选择。默认沿用原版红标 Poppy Red #F3111F。指定黄标、阳光黄、浅黄或 Sunshine Yellow 时加 `--label yellow`，使用 #FFE48B。只切换织唛底色，保持眼睛、橙喙、位置和袋面不变。[看黄标整包](examples/preview-yellow.svg) · [看织唛近景](assets/sunshine.png)。两色均为屏幕参考，批量制作前核对纱线实样。
- 读取客户版型，统一成毫米。区分袋口宽、可见正面高、底深、底部收窄、切角、提带、缝份、禁印区。优先使用工厂确认的**成品可见轮廓**。若只有照片，可做比例预览并标明假设。必要尺寸缺失时先做预览，再列出打样前需要确认的项。

## 生成

在技能根目录调用本地 Python 3.9+，无第三方依赖。把 `--out` 定向到用户项目的新文件夹，避免覆盖旧稿。Windows 可用 `py -3` 代替 `python`。

```sh
python scripts/render.py --out proof/original
python scripts/render.py --label yellow --out proof/sunshine
python scripts/render.py --width 330 --height 380 --depth 100 --corner bevel --cut 50 --out proof/book
python scripts/render.py --width 410 --height 300 --corner round --cut 35 --out proof/wide
python scripts/render.py --width 300 --height 300 --corner square --out proof/square
python scripts/render.py --width 420 --bottom-width 300 --height 310 --corner square --out proof/taper
python scripts/render.py --profile examples/profile.json --out proof/custom
```

- 无版型参数时采用 330 × 380、底深 100、无独立侧片、两下角各切 50 × 50，底边剩 230。提带高 215、宽 22、袋口折边 30 为示意。只给新宽高时默认为平底直角，底深 0。指定底深时默认切角为底深一半，可用 `--corner`、`--cut` 覆盖。圆角的 cut 表示半径。梯形的 `--bottom-width` 量在切角或圆角起点。
- 用 `--hem`、`--drop`、`--strap` 改折边高、提带外高和带宽。`--tag-top`、`--bird-y` 均自袋口往下量，分别定位侧标顶点与双脚中点。`--bird-scale 0.92` 让伞和小鸥整体等比缩小 8%。若有冲突，先选连续的直缝，再调高度或等比缩小。
- 异形包可用 JSON 数组，每行 `[y, 左边x, 右边x]`，从上到下按 y 严格递增，以外接矩形左上角为零点，各行之间直线连接。勿与尺寸或切角参数混用。可另传底深。每一水平截面只能有一段连续面料。脚和侧标所处的缝段需足够平直。
- 过窄、曲边、带穿孔或含口袋的刀模按下节手工适配。脚本适合宽高比 0.42 至 2.3，袋口、外接宽和高均至少 120 mm。超出范围时不要强行拉伸。

## 手工换版与检查

1. 在矢量软件中按毫米建立正面可见轮廓。导入 [分层母稿](examples/print.svg)，复制后解除外层剪切蒙版，保留字母完整路径。图层名为 `letter-H`、`letter-E`、`letter-L1`、`letter-L2`、`letter-O`。
2. 让 H 从左缝探出，E 抬高，第一只 L 切到底边，第二只 L 接近 O，O 掠过右下角。按字移动，保持笔画比例与倾角。原版相邻处可见约 2–4 mm 布色间隙，防止笔画粘连。横版加大字间距，窄版优先保住 E 和 O 的内白。用新轮廓裁切，检查折底后的形状。
3. [红伞小鸥](assets/rain.svg) 是一个整体。以图内 (210,108) 为锚点，置于右缝约距顶 29% 高度处，脚底连线顺着局部缝线，头朝左。脚触缝、眼睛不被裁，保留短腿、细雨、长伞柄、大红伞。左上角留空，伞与 E、L、O 之间保留明确布色。优先换位置，其次等比缩放。若工艺禁印到边，提供内移预览并说明落脚变化。
4. 分别使用[红底原图](assets/eyes.png)或[黄底图](assets/eyes-yellow.png)，原样嵌入。禁止重绘、镜像、拉伸、裁切或居中校正瞳孔。高密哑光细纹织唛夹在右上侧缝，独立于袋面印花。单面露出 25 × 26，原图占 25 × 14.5，上下各补 5.75 同色底。展开 62 × 26，左右各 6 缝份，x=31 对折。以供应商织造精度和实样确认小瞳孔及橙色喙。
5. 打开新生成的预览进行目视检查。检查袋口、提带、袋底折线、缝份和口袋遮挡，尤其是斜边及偏心轮廓。核对脚落点、雨线与车线、字母间隙、O 内孔和侧标。使用新版 `print.svg` 交叉检查裁切。必要时调整参数重出或手动改稿，说明人工变动。用 `python scripts/check.py proof/original` 检查指定输出目录的结构、尺寸和原标嵌入，替换为实际目录。省略目录时只测试预设案例。视觉审查另做。

## 交付

交付 `preview.svg` 装配预览、`print.svg` 透明底印花、`label.svg` 独立织唛、`spec.json` 尺寸与定位。脚本输出为成品轮廓内的分层图，无袋身缝份和印花出血。按供应商刀模扩出血并确认是否可先印后车，打样核对色样、缩率和最细线宽。避免把预览车线或侧标印在袋面。

如需上肩演示，依照正面及校园参考的构图，使用成年模特、简洁中性色着装与柔光。按新袋型贴合布纹和透视，保留两个切角或新轮廓。复核字母顺序和眼睛原图，还原不了的部分明确标为模拟。不要加口号、二维码、服饰或其他情节。
