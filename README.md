# 深度学习课程设计：基于近红外光谱的物质成分定量检测

光学工程课程设计项目。用近红外光谱（Tecator 公开数据集）预测物质成分含量（水分 / 脂肪 / 蛋白质），对比三种经典机器学习回归方法：PLS 偏最小二乘、岭回归、随机森林。

## 结果概要
- PLS 表现最优，三种成分的测试集 R² 约 0.95；
- 岭回归次之，随机森林较弱。

## 文件说明
- `experiment.py`：实验主脚本（下载数据 → 训练三个模型 → 交叉验证选参 → 评估 R²/RMSE/MAE → 出图）
- `generate_report.py`：生成课程设计报告（docx）的脚本

## 运行环境
- Python 3.14
- scikit-learn、pandas、matplotlib、python-docx、seaborn

## 运行方式
```bash
python experiment.py
```
