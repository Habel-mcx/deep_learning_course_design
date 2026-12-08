# -*- coding: utf-8 -*-
"""
近红外光谱（Tecator）物质成分定量检测实验
专业：光学工程 —— 经典机器学习回归
方法对比：PLS 偏最小二乘 / 岭回归 Ridge / 随机森林 RandomForest
"""
import json
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.datasets import fetch_openml
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.cross_decomposition import PLSRegression
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 课程设计/
DATA_DIR = os.path.join(BASE, 'data')
FIG_DIR = os.path.join(BASE, 'figures')
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(FIG_DIR, exist_ok=True)

RANDOM = 42

# ---------- 1. 加载数据 ----------
print('正在加载 Tecator 数据集 ...')
bunch = fetch_openml('tecator', version=1, as_frame=True, parser='auto')
frame = bunch.data          # 除 fat 外的所有列
fat_col = bunch.target      # fat 被 OpenML 标记为目标列

abs_cols = [f'absorbance_{i}' for i in range(1, 101)]
X = frame[abs_cols].to_numpy(dtype=float)
moisture = frame['moisture'].to_numpy(dtype=float)
protein = frame['protein'].to_numpy(dtype=float)
fat = np.asarray(fat_col, dtype=float)

targets = {'moisture': moisture, 'fat': fat, 'protein': protein}
target_cn = {'moisture': '水分', 'fat': '脂肪', 'protein': '蛋白质'}
n_samples, n_features = X.shape
wavelength = np.linspace(850, 1050, n_features)

print(f'样本数 = {n_samples}, 波长数 = {n_features}')
print(f'波长范围 = {wavelength[0]:.0f} ~ {wavelength[-1]:.0f} nm')

# 存一份数据到 data/ 供参考
pd.DataFrame(X, columns=[f'wavelength_{i}' for i in range(n_features)]).to_csv(
    os.path.join(DATA_DIR, 'tecator_absorbance.csv'), index=False)
pd.DataFrame({'moisture': moisture, 'fat': fat, 'protein': protein}).to_csv(
    os.path.join(DATA_DIR, 'tecator_targets.csv'), index=False)

# ---------- 2. 原始光谱图 ----------
fig, ax = plt.subplots(figsize=(7, 3.6))
cmap = plt.cm.viridis(np.linspace(0.15, 0.9, 15))
for i, c in enumerate(cmap):
    ax.plot(wavelength, X[i], color=c, lw=0.9)
ax.set_xlabel('波长 (nm)')
ax.set_ylabel('吸光度 (absorbance)')
ax.set_title('近红外光谱示例（Tecator，15 个样本）')
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(FIG_DIR, 'fig_spectra.png'), dpi=150)
plt.close(fig)
print('已生成 fig_spectra.png')

# ---------- 3. 模型定义 ----------
def make_models():
    return {
        'PLS': (
            Pipeline([('scaler', StandardScaler()),
                      ('model', PLSRegression())]),
            {'model__n_components': list(range(2, 16))}),
        'Ridge': (
            Pipeline([('scaler', StandardScaler()),
                      ('model', Ridge())]),
            {'model__alpha': np.logspace(-3, 3, 25)}),
        'RandomForest': (
            RandomForestRegressor(n_estimators=300, random_state=RANDOM, n_jobs=-1),
            {'max_depth': [None, 10, 20]}),
    }


def evaluate(pipe, param_grid, X_train, y_train, X_test, y_test):
    gs = GridSearchCV(pipe, param_grid, cv=5, scoring='r2', n_jobs=-1)
    gs.fit(X_train, y_train)
    y_pred = gs.predict(X_test)
    return {
        'best_params': {k.split('__')[-1]: v for k, v in gs.best_params_.items()},
        'R2': float(r2_score(y_test, y_pred)),
        'RMSE': float(np.sqrt(mean_squared_error(y_test, y_pred))),
        'MAE': float(mean_absolute_error(y_test, y_pred)),
        'y_pred': y_pred,
    }


results = {'targets': {}, 'n_samples': n_samples, 'n_features': n_features,
           'wavelength_range': [850, 1050]}
preds = {}      # target -> model -> y_pred（供画图）
test_sets = {}  # target -> y_test

for tname, y in targets.items():
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM)
    results['targets'][tname] = {}
    preds[tname] = {}
    test_sets[tname] = y_test
    print(f'\n===== 目标成分：{target_cn[tname]} ({tname}) =====')
    for mname, (pipe, grid) in make_models().items():
        r = evaluate(pipe, grid, X_train, y_train, X_test, y_test)
        results['targets'][tname][mname] = {
            'R2': r['R2'], 'RMSE': r['RMSE'], 'MAE': r['MAE'],
            'best_params': r['best_params']}
        preds[tname][mname] = r['y_pred']
        print(f"  {mname:13s} R2={r['R2']:.4f}  RMSE={r['RMSE']:.4f}  MAE={r['MAE']:.4f}  {r['best_params']}")

results['train_size'] = int(X_train.shape[0])
results['test_size'] = int(X_test.shape[0])

# ---------- 4. 脂肪含量：预测 vs 真实 散点图 ----------
yt = test_sets['fat']
fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.6), sharex=True, sharey=True)
for ax, mname in zip(axes, ['PLS', 'Ridge', 'RandomForest']):
    yp = preds['fat'][mname]
    r2 = results['targets']['fat'][mname]['R2']
    rmse = results['targets']['fat'][mname]['RMSE']
    ax.scatter(yt, yp, s=28, alpha=0.7, edgecolors='k', linewidths=0.3)
    lim = [min(yt.min(), yp.min()) - 1, max(yt.max(), yp.max()) + 1]
    ax.plot(lim, lim, 'r--', lw=1, label='理想 y=x')
    ax.set_xlim(lim); ax.set_ylim(lim)
    ax.set_xlabel('真实脂肪含量 (%)')
    ax.set_title(f'{mname}\nR²={r2:.3f}  RMSE={rmse:.3f}')
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
axes[0].set_ylabel('预测脂肪含量 (%)')
fig.suptitle('脂肪含量预测：预测值 vs 真实值', y=1.02)
fig.tight_layout()
fig.savefig(os.path.join(FIG_DIR, 'fig_scatter_fat.png'), dpi=150, bbox_inches='tight')
plt.close(fig)
print('已生成 fig_scatter_fat.png')

# ---------- 5. 三种成分 × 三种方法 R² 对比柱状图 ----------
model_cn = {'PLS': 'PLS 偏最小二乘', 'Ridge': '岭回归', 'RandomForest': '随机森林'}
fig, ax = plt.subplots(figsize=(7, 3.8))
xpos = np.arange(len(targets))
width = 0.26
colors = ['#4C78A8', '#F58518', '#72B7B2']
for i, mname in enumerate(['PLS', 'Ridge', 'RandomForest']):
    vals = [results['targets'][t][mname]['R2'] for t in targets]
    bars = ax.bar(xpos + (i - 1) * width, vals, width, label=model_cn[mname], color=colors[i])
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.004, f'{v:.3f}',
                ha='center', va='bottom', fontsize=8)
ax.set_xticks(xpos)
ax.set_xticklabels([target_cn[t] for t in targets])
ax.set_ylabel('测试集 R²')
ax.set_ylim(0, 1.05)
ax.set_title('三种方法对三种成分的预测性能（R²）')
ax.legend(fontsize=8)
ax.grid(axis='y', alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(FIG_DIR, 'fig_compare.png'), dpi=150)
plt.close(fig)
print('已生成 fig_compare.png')

# ---------- 6. 保存结果 ----------
with open(os.path.join(BASE, 'results.json'), 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print('\n结果已保存到 results.json')
