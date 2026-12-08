# -*- coding: utf-8 -*-
"""
生成《深度学习课程设计》报告 docx。
读取 results.json 和 figures/ 下的图，输出到 课程设计/ 目录。
"""
import json
import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_DIR = os.path.join(BASE, 'figures')
OUT = os.path.join(BASE, '深度学习课程设计报告.docx')

with open(os.path.join(BASE, 'results.json'), encoding='utf-8') as f:
    R = json.load(f)

T = R['targets']
CN = {'moisture': '水分', 'fat': '脂肪', 'protein': '蛋白质'}
M_CN = {'PLS': 'PLS 偏最小二乘', 'Ridge': '岭回归', 'RandomForest': '随机森林'}
ORDER = ['PLS', 'Ridge', 'RandomForest']


def r2(t, m):
    return T[t][m]['R2']


def rmse(t, m):
    return T[t][m]['RMSE']


def mae(t, m):
    return T[t][m]['MAE']


# ---------- 文档基础设置 ----------
doc = Document()
style = doc.styles['Normal']
style.font.name = 'Times New Roman'
style.font.size = Pt(12)
style._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')


def set_font(run, cn='宋体', en='Times New Roman', size=12, bold=False):
    run.font.name = en
    run.font.size = Pt(size)
    run.bold = bold
    run._element.rPr.rFonts.set(qn('w:eastAsia'), cn)


def para(text, size=12, bold=False, cn='宋体', align=None, space_after=6,
         line_spacing=1.5, first_indent=True):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    if first_indent and align is None:
        p.paragraph_format.first_line_indent = Pt(size * 2)
    run = p.add_run(text)
    set_font(run, cn=cn, size=size, bold=bold)
    return p


def heading(text, size=14):
    return para(text, size=size, bold=True, cn='黑体', first_indent=False,
                space_after=6, line_spacing=1.3)


def caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    run = p.add_run(text)
    set_font(run, cn='宋体', size=10.5, bold=False)
    return p


def add_figure(path, width_in, cap):
    doc.add_picture(path, width=Inches(width_in))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption(cap)


# ---------- 封面/标题 ----------
para('基于近红外光谱的物质成分定量检测', size=18, bold=True, cn='黑体',
     align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=False, space_after=4)
para('—— 深度学习课程设计报告', size=14, bold=False, cn='黑体',
     align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=False, space_after=12)

for line in ['学号-姓名：＿＿＿＿＿＿＿＿＿＿＿＿',
             '专    业：光学工程',
             '提交日期：2026 年 12 月',
             '代码仓库（GitHub）：＿＿＿＿＿＿＿＿＿＿＿＿']:
    para(line, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=False,
         space_after=2)

para('', first_indent=False)

# ---------- 摘要 ----------
heading('摘要')
para('近红外光谱（NIR）技术通过测量物质对近红外光的吸收，可在不破坏样品的前提下快速反推其化学成分含量，'
     '是光学工程中"光学检测与光谱分析"的典型应用。本报告以公开的 Tecator 肉类近红外光谱数据集为对象，'
     '该数据集包含 240 个样本、100 个波长（850–1050 nm）的吸收光谱，以及水分、脂肪、蛋白质三种成分含量。'
     '本研究采用经典机器学习中的三种回归方法——偏最小二乘回归（PLS）、岭回归（Ridge）和随机森林'
     '（Random Forest）——对三种成分进行定量预测，并用 5 折交叉验证选择超参数。'
     f'实验结果表明，PLS 对三种成分的测试集决定系数 R² 均最高（约 {r2("moisture","PLS"):.3f}、'
     f'{r2("fat","PLS"):.3f}、{r2("protein","PLS"):.3f}），验证了 PLS 作为光谱定量分析"金标准"方法的有效性。')
para('关键词：近红外光谱；光谱定量分析；偏最小二乘回归；机器学习；回归', size=11, first_indent=False)

# ---------- 一、研究问题 ----------
heading('一、研究问题')
para('在食品、农产品、化工、制药等行业中，成分含量的检测通常依赖化学分析，需要取样、破坏样品且耗时较长。'
     '近红外光谱技术利用物质在近红外波段（780–2500 nm）对光的吸收特性，通过一次光谱扫描即可快速、无损地'
     '估计样品中水分、脂肪、蛋白质等成分含量，是光谱仪器的核心应用场景之一，与光学工程专业高度相关。')
para('本研究要解决的具体问题是：给定一条近红外吸收光谱（100 个波长点的吸光度），能否用机器学习方法准确地'
     '预测样品中的水分、脂肪、蛋白质含量？进一步地，哪种回归方法最适合这类光谱数据？')

# ---------- 二、数据与实验环境 ----------
heading('二、数据与实验环境')
para('数据集采用公开的 Tecator 近红外光谱数据集（来源：OpenML，数据集编号 505）。该数据集包含 '
     f'{R["n_samples"]} 个肉类样本，每个样本在 {R["n_features"]} 个波长（'
     f'{R["wavelength_range"][0]}–{R["wavelength_range"][1]} nm）处测得吸光度，'
     '并给出了水分、脂肪、蛋白质三种成分的百分比含量（作为预测目标）。')
para('数据按 8:2 随机划分为训练集与测试集（训练集 %d 个、测试集 %d 个样本，随机种子固定以保证可复现）。'
     % (R['train_size'], R['test_size']))
para('实验环境：Python 3.14 + scikit-learn 1.9 + matplotlib + pandas，普通个人计算机 CPU 即可完成，无需 GPU。')

# ---------- 三、方法与技术 ----------
heading('三、方法与技术')
para('本研究对比三种经典机器学习回归方法，覆盖"领域标准方法、线性对照、非线性对照"三个层次：')
para('（1）偏最小二乘回归（PLS）：光谱定量分析领域的经典"金标准"方法。光谱相邻波长之间高度共线，'
     'PLS 通过同时分解自变量与因变量，提取最能解释成分变化的潜在变量（主成分），实现降维与回归一体化，'
     '天然适合高维共线的光谱数据。')
para('（2）岭回归（Ridge）：经典线性回归加入 L2 正则化，能缓解特征共线性带来的不稳定，作为线性对照方法。')
para('（3）随机森林（Random Forest）：基于决策树的非线性集成方法，用于检验本问题是否需要非线性建模。')
para('数据预处理：对 PLS 与岭回归先做特征标准化（使各波长吸光度处于同一尺度）；随机森林对尺度不敏感，'
     '无需标准化。所有方法的超参数（PLS 主成分数、岭回归的正则系数 α、随机森林的最大深度）均通过'
     ' 5 折交叉验证在训练集上选择。')

# ---------- 四、设计与实现 ----------
heading('四、设计与实现')
para('整体流程为：加载数据 → 划分训练/测试集 → 特征标准化 → 交叉验证选择超参数 → 训练模型 → '
     '预测测试集 → 计算 R²、RMSE、MAE 三个指标。核心代码如下（基于 scikit-learn）：')
code = (
    "from sklearn.cross_decomposition import PLSRegression\n"
    "from sklearn.linear_model import Ridge\n"
    "from sklearn.ensemble import RandomForestRegressor\n"
    "from sklearn.model_selection import GridSearchCV\n"
    "from sklearn.pipeline import Pipeline\n"
    "from sklearn.preprocessing import StandardScaler\n\n"
    "# 三种方法 + 超参数搜索空间\n"
    "models = {\n"
    "    'PLS':  (Pipeline([('s', StandardScaler()),\n"
    "                        ('m', PLSRegression())]),\n"
    "             {'m__n_components': range(2, 16)}),\n"
    "    'Ridge':(Pipeline([('s', StandardScaler()),\n"
    "                        ('m', Ridge())]),\n"
    "             {'m__alpha': np.logspace(-3, 3, 25)}),\n"
    "    'RF':   (RandomForestRegressor(n_estimators=300,\n"
    "                                    random_state=42),\n"
    "             {'max_depth': [None, 10, 20]}),\n"
    "}\n"
    "# 5 折交叉验证 + 测试集评估 R² / RMSE / MAE\n"
    "gs = GridSearchCV(pipe, grid, cv=5, scoring='r2')\n"
    "gs.fit(X_train, y_train)\n"
    "y_pred = gs.predict(X_test)\n"
)
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(6)
p.paragraph_format.line_spacing = 1.0
run = p.add_run(code)
set_font(run, cn='宋体', en='Courier New', size=9, bold=False)

# ---------- 五、实验与结果 ----------
heading('五、实验与结果')
para('图 1 展示了数据集中的若干近红外吸收光谱，可以看到不同样本的光谱形状相近、但整体吸光度高低不同，'
     '其差异即对应成分含量的差异。')
add_figure(os.path.join(FIG_DIR, 'fig_spectra.png'), 5.4, '图 1  近红外吸收光谱示例（15 个样本）')

para('三种方法对三种成分的测试集预测性能见表 1。PLS 在全部三种成分上均取得最高的 R² 与最低的 RMSE、MAE；'
     '岭回归次之、与之接近；随机森林明显偏低。')
# 表格
table = doc.add_table(rows=1 + 9, cols=5)
table.style = 'Table Grid'
table.alignment = WD_TABLE_ALIGNMENT.CENTER
hdr = table.rows[0].cells
for i, txt in enumerate(['方法', '指标', '水分', '脂肪', '蛋白质']):
    hdr[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = hdr[i].paragraphs[0].add_run(txt)
    set_font(r, cn='黑体', size=10.5, bold=True)

row_i = 1
for m in ORDER:
    for metric, key in [('R²', 'R2'), ('RMSE', 'RMSE'), ('MAE', 'MAE')]:
        cells = table.rows[row_i].cells
        vals = [M_CN[m] if metric == 'R²' else '',
                metric,
                f"{T['moisture'][m][key]:.3f}" if key == 'R2' else f"{T['moisture'][m][key]:.2f}",
                f"{T['fat'][m][key]:.3f}" if key == 'R2' else f"{T['fat'][m][key]:.2f}",
                f"{T['protein'][m][key]:.3f}" if key == 'R2' else f"{T['protein'][m][key]:.2f}"]
        for j, v in enumerate(vals):
            cells[j].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = cells[j].paragraphs[0].add_run(v)
            set_font(run, cn='宋体', size=10.5,
                     bold=(metric == 'R²' and j == 0))
        row_i += 1
# 合并方法名列（每个方法占 3 行）
for k, m in enumerate(ORDER):
    start = 1 + k * 3
    cell = table.cell(start, 0).merge(table.cell(start + 2, 0))
    cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
caption('表 1  三种方法对三种成分的测试集预测性能（R² 越高越好，RMSE/MAE 越低越好）')

para('以脂肪含量为例，图 2 给出三种方法预测值与真实值的散点图，点越贴近对角线（理想 y=x）说明预测越准。'
     '可见 PLS 与岭回归的点紧密分布在对角线附近，而随机森林存在较多偏离。')
add_figure(os.path.join(FIG_DIR, 'fig_scatter_fat.png'), 6.1, '图 2  脂肪含量预测值与真实值对比（虚线为理想 y=x）')

para('图 3 以柱状图直观对比了三种方法对三种成分的 R²。综合来看，PLS 表现最优、最稳定，'
     '说明线性潜变量方法更契合光谱数据的结构。')
add_figure(os.path.join(FIG_DIR, 'fig_compare.png'), 5.4, '图 3  三种方法对三种成分的预测性能（R²）对比')

# ---------- 六、分析与思考 ----------
heading('六、分析与思考')
para('本研究验证了：面对高维、强共线的近红外光谱数据，PLS 回归能在小样本下取得约 0.95 的 R²，'
     '精度高且模型简单可解释；岭回归性能接近 PLS，也证明了光谱数据大体呈线性结构；'
     '随机森林在小样本高共线回归上容易过拟合，表现最差。')
para('本方法的优势在于：无需 GPU、训练快速、模型可解释（PLS 的载荷可用于分析哪些波段对成分预测更重要），'
     '且完全基于公开数据与开源库，可复现。')
para('不足之处与改进方向：')
para('（1）未使用光谱预处理，可尝试 Savitzky-Golay 平滑、标准正态变量（SNV）、一阶/二阶导数等，'
     '以消除基线漂移与散射影响，进一步提升精度；')
para('（2）未做波段选择，可结合 PLS 的变量重要性投影（VIP）筛选关键波长，简化模型；')
para('（3）数据量较小（240 个样本），可用更大数据集或交叉验证以外的独立外部数据进一步验证泛化能力；')
para('（4）可进一步尝试一维卷积神经网络（1D-CNN）等深度学习方法，检验非线性模型能否超越 PLS。')

# ---------- 参考文献 ----------
heading('参考文献')
for i, ref in enumerate([
    'Tecator 近红外光谱数据集，OpenML dataset 505，https://www.openml.org/search?type=data&status=active&id=505',
    'Wold S, Sjöström M, Eriksson L. PLS-regression: a basic tool of chemometrics. Chemometrics and Intelligent Laboratory Systems, 2001, 58(2): 109-130.',
    'scikit-learn: Machine Learning in Python, https://scikit-learn.org',
], start=1):
    para(f'[{i}] {ref}', size=10.5, first_indent=False, line_spacing=1.3)

doc.save(OUT)
print('报告已生成:', OUT)
