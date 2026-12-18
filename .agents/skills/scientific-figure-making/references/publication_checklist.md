# 投稿前图表检查

按当前目标期刊、项目约定和图的用途检查；不适用项记为 N/A 并说明原因。期刊的实际要求优先于这里的常见做法。`scripts/check_figure.py` 只检查部分文件属性，不能替代布局、科学表达和稿件中最终显示效果的审阅。

## 尺寸与分辨率

- 在目标稿件的实际显示尺寸检查文字、线条和图例可读性。建议从接近最终尺寸的 `figsize` 开始；允许在 Word/LaTeX 中缩放矢量图，缩放后重新核验字号、线宽与视觉层级。
- 明确导出尺寸与稿件显示尺寸。PDF 的 `--width-in / --height-in` 核验可见页面（CropBox）的导出物理尺寸，容差为 0.1 in；包含旋转与 UserUnit。使用 `bbox_inches='tight'` 会改变导出尺寸，需以实际文件为准。
- 位图用同组参数指定最终显示尺寸，检查两轴的有效 DPI；不指定时仅使用 DPI 元数据。扩大显示尺寸可能使分辨率不足。DPI 阈值按期刊和图像类型设置，300 DPI 只是脚本默认值。
- SVG/EPS 的物理尺寸当前不能由该脚本完整检查；使用合适的独立工具核验并记录结果，不能把 UNKNOWN 当作 PASS。

## 文件格式与字体

- 线条与文字优先矢量 PDF/SVG，图像按期刊要求使用 PNG/TIFF 等格式；混合图可包含位图，但需要核验最终显示分辨率。
- JPEG 是有损格式，数据图优先无损格式；照片是否可用 JPEG 由用途和期刊规定，不作统一禁令。
- 核验字体嵌入、缺字和跨设备显示。Matplotlib 的 `pdf.fonttype=42` 是常见选择，不能推导出所有期刊只允许 TrueType。Type 3 字体需按期刊规则检查，不能一概断言其一定模糊或不可用。
- 字体、最小字号、子图标签格式遵循当前期刊要求或已有项目约定；不要根据出版商名称套用固定字体。未给定要求时使用可读、一致的少量字体。
- PDF 字体脚本包含页面和 Form XObject 的资源检查，但不核验实际字形可读性，也不测量最终稿件内的字号；这些仍需视觉检查。

## 视觉与语义

- 颜色、线型、marker 或直接标签能支持区分；需要时用灰度或色觉模拟检查。保留已有可访问的项目配色，不强制指定色板。
- 连续色阶与顺序/发散语义匹配；发散中心由参照值决定，不一律设为 0。需要读数的颜色编码配清晰的 colorbar、标签和适用单位。
- 坐标标签、单位、对数/归一化等变换清晰，精度与数据相称。
- 柱长通常需要有意义的零基线；折线、散点、分布图允许合理限制范围，但不能误导幅度比较。断轴必须明确标记。
- 图例、子图标签和刻度不遮挡数据、不越界，多面板的样式一致；不同坐标范围需清楚标识。
- 小样本或分布形状重要时呈现观测值或分布；不要让均值柱掩盖关键差异。双轴、分类变量连线、3D 等可能误导的编码必须有合理用途和清晰保护措施。
- 按图的实际类型查阅 [viz_pitfalls.md](viz_pitfalls.md)，将其中经验性阈值和例子作为审阅提示，不转化为所有图通用的硬门槛。

## 不确定性与统计

- 有误差棒、区间、阴影或箱线时，图注明确其定义（例如 SD、SEM、置信区间、分位数，以及箱线须的规则）和相关样本量/分析单位。
- 存在重复、配对、聚类或随机种子时说明不确定性基于哪个层级；不得把相关观测当成独立重复。
- 只有进行了推断检验时才要求交代检验方法、假设及适用的多重比较校正；只有使用显著性符号时才要求解释符号。描述性区间不自动要求 p 值或显著性检验。
- 没有误差棒不自动构成错误。确定性量、总体描述或单次观测按其含义呈现，并说明限制；需要支持变异性或推断的主张时必须有相应证据。

## 中文或混排图

- 需要中文时可使用 `setup_style(lang='zh')`，检查实际字体是否存在、汉字与负号是否正确渲染。
- 字体回退、数字与变量字体遵循项目和期刊约定，不统一强制 Times New Roman；图中文字语言遵循论文和用户要求。

## 文件审计与最终验收

```bash
python .agents/skills/scientific-figure-making/scripts/check_figure.py results/figures/01_line.pdf \
    --width-in 3.5 --height-in 2.625 --strict
python .agents/skills/scientific-figure-making/scripts/check_figure.py results/figures/01_line.png \
    --min-dpi 300 --width-in 3.5 --height-in 2.625 --strict
```

示例从项目根目录执行，按目标期刊要求替换文件和参数。文件检查状态：

| 状态 | 含义 | strict 退出码 |
|---|---|---|
| PASS | 该脚本支持且适用的文件检查未发现问题 | 0 |
| WARN / INFO | 需判断或说明的提示，仍需审阅 | 0 |
| UNKNOWN | 必需检查未执行或不受支持，例如缺依赖 | 3 |
| FAIL | 文件损坏或已核验要求不满足 | 2 |

多文件同时存在 FAIL 和 UNKNOWN 时返回 2。退出码 0 不表示整份清单或视觉 QA 已通过；不使用 `--strict` 时退出码也不能用于合规判定。

### 按实际栏宽检查 PDF

```bash
python .agents/skills/scientific-figure-making/scripts/check_figure.py results/figures/plot.pdf --strict --display-width-in 3.4 --min-font-pt 7 --min-stroke-pt 0.4
```

`--display-width-in` 按最终放置宽度等比换算，自动开启 `--pdf-layout`。只给 `--pdf-layout` 时按原尺寸。上面的 `--width-in` 和 `--height-in` 仍检查 PDF 导出尺寸。字号按文字段统计，线宽取可解析描边的最小值。默认 7 和 0.4 PDF 点仅作提醒，按期刊要求调整。位置以原图 PDF 点表示。检查文字重叠、裁切、直线穿字和小型填充标记中心压字的候选位置。转曲文字、位图、复杂裁剪、非等比缩放和有意叠放须看实际页面。缺依赖或无可提取文字时记录检查缺口。

### 比较候选图所在整页

```bash
python .agents/skills/scientific-figure-making/scripts/preview_figure.py --label fig:case results/figures/plot.pdf results/figures/alternative.pdf
```

从项目根目录运行，仅编译可信稿件。默认主稿 `paper/main.tex`，用 `--main article.tex` 指定文件名，分文件用 `--source sections/results.tex` 指定含图文件（均相对 `paper/`）。需要 latexmk、近期 LaTeX、PyMuPDF 与 Pillow。默认 pdfLaTeX，可选 `--engine xelatex` 或 `lualatex`。需要唯一标签、一个直接引用图片的 `figure` 或 `figure*`。原图与候选图同列即可比较。默认沿用放置参数；双栏稿可对单张候选加 `--span both` 比较单栏与跨栏，按各自行宽排版。

同批候选共用一份 `paper/` 与 `results/figures/` 临时副本，各自单独编译，在 `tmp/figure-preview-*/` 输出整页 PNG 与多方案对照，终端按输入序号报告物理页、放置宽度与编译提示。等比无裁剪时可用报告宽度检查原图。核对题注、分页、正文引用和留白。多图浮动体、自定义宏、额外路径或特殊编译配置超出脚本范围时，用项目既有编译流程在副本中预览。

在绘图脚本仍持有 Matplotlib Figure 时调用 `visual_qa.audit_layout(fig)` 检查缺字、越界与刻度重叠。`visual_qa.py <file> --preview ...` 仅渲染文件预览，不执行 Figure 布局审计。最后查看预览和稿件中的实际尺寸，对照源数据确认结论；在 `docs/10_figure_report.md` 记录文件审计、视觉检查、未完成项及适用例外。

### 同稿系列配色

从项目根目录按 09 的图表计划首次登记。下例为同一稿件中最多并列 3 个系列的折线图。只看建议加 `--preview`，不写文件。

```bash
python .agents/skills/scientific-figure-making/scripts/paper_palette.py --paper main --kind line --max-series 3 model baseline control
```

在绘图脚本中，从本技能的 `scripts/` 导入。以下示例绘制同稿中只含两个系列的另一张图，x、values 和 ax 来自实际绘图代码。

```python
from paper_palette import paper_palette

names = ["control", "model"]
styles = paper_palette(names, paper="main", kind="line")["styles"]
for key in names:
    ax.plot(x, values[key], label=key, **styles[key])
ax.legend()
```

`line`、`scatter`、`bar` 分别返回对应绘图参数，`box` 用于已启用填充的箱体，`diagram` 返回节点颜色。首次可用 `approved={"model": "#3957B6"}` 登记已有颜色，或按要求用 `--preset` 指定三套之一。多稿项目分配不同 paper ID。已有映射优先，与本稿冲突时停止改色，核对作者要求后统一调整并复核整套图。并行出图前先登记完整系列，避免并发更新。超过 6 组查看分面提示。

### 只改样式、重复出图与拼版

```python
from paper_palette import paper_palette
from plot_guard import inspect_plot, style_series

before, coverage = inspect_plot(fig)
styles = paper_palette(["model"], paper="main")["styles"]
unused = style_series(fig, {"model": {"color": styles["model"]["color"]}})
for ax in fig.axes:
    if ax.get_legend() is not None:
        ax.legend()
after, findings = inspect_plot(fig, before)
print(coverage, unused, findings)
```

实际使用时在创建图例前套用样式，再按原参数生成图例。多次运行可在项目 tmp 中用 JSON 暂存 before。核对数据、误差线、散点、柱、热图及坐标范围。标记大小也可能编码数据。FAIL 时先解释或修复差异，WARN 查图例、色条、基线和跨面板配色，UNKNOWN 回到源数据与实际画面。自定义图元、共享图例、双轴归属和统计含义另核。数据更新后重新建立基准。

规则拼版用 `panel_mm(fig, 170, rows=[[0,1]], gap_mm=2, labels=["(a)","(b)"])` 返回毫米边界和提示。编号从 0 开始，按图中轴的创建顺序，行检查上下边，列用 `columns` 检查左右边。以完整画布等比放置为前提。紧裁、PPT 拼版和最终 PDF 另按实际边界核对。

### 已核验的期刊硬要求

02 表的“对象与限制”中可直接写 `fig:{"formats":["pdf"],"max_width_mm":90,"min_font_pt":8,"min_stroke_pt":0.4}`。示例数值仅演示语法。保留来源、日期、适用性，只填该图实际适用的明确要求。单栏、跨栏、照片和线条图条件不同则分行，选对应 ID。示例 `check_figure.py plot.pdf --strict --rule J1 --display-width-in 3.4`。独立位图用 `fig:{"formats":["tif","tiff"],"min_dpi":600}` 并给实际 `--width-in` 和 `--height-in`。脚本读取所选行，不联网。PDF 内嵌图片沿用 paper-audit 的 `visual_check.py --min-dpi`，混合图按面板核对。其他要求按 02 实看。

### 重跑时定位旧图

仅在反复更新、混合拼版且没有等效依赖管理时，从项目根调用本技能的 `scripts/figure_links.py`。每次实际生成并核验后按顺序登记，首个路径是产物，后接该产物的全部直接输入。示例省略脚本目录。

```bash
python figure_links.py record results/figures/a.pdf results/tables/summary.csv results/figures/a.py
python figure_links.py record figures.pptx results/figures/a.pdf results/figures/b.pdf
python figure_links.py record results/figures/pair.pdf figures.pptx
python figure_links.py record paper/build/main.pdf results/figures/pair.pdf paper/main.tex --fls paper/build/main.fls
python figure_links.py check --output paper/build/main.pdf
```

对每个受影响的拼版列全输入，PPT 按文件检查，页码仍查 10。论文登记加入实际分文件及其他输入，配套同次编译的 recorder 日志可核对列出的图片和输出路径。项目内相对路径，登记会替换该产物在 `results/figures/figure-links.json` 的输入与 SHA-256，其他记录保留。先 check，沿上游逐项复核再登记，禁止仅为清除提示重录。多个目标可重复给出 --output，共用的输入只读取一次。省略 --output 查全部。paper-audit 的 gate 只对已登记成图链中的当前主稿或 PDF 自动复核相关输出。临时编译目录会被清理时只登记稳定交付的 PDF。0 表示已登记字节相符，2 表示受影响，3 表示覆盖不足或登记失败。此检查无法证明最初绑定正确或检测未登记的依赖。
