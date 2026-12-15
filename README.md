# TelcoChurn · 电信用户流失预测

[![Baseline](https://github.com/bingqilin456/TelcoChurn/actions/workflows/baseline.yml/badge.svg)](https://github.com/bingqilin456/TelcoChurn/actions/workflows/baseline.yml)

如果每次联系都要花钱，而漏掉一位流失客户的损失更大，应该优先联系哪些人？[开发 Notebook](TelcoChurn.ipynb) 从客户合同、在网时长和服务信息出发，比较流失风险排序，并用一组假设成本演示阈值决策。

当前是项目 09 的**可复现开发基线**，不是正式任务书或最终报告。使用 [IBM 公开样本](https://github.com/IBM/telco-customer-churn-on-icp4d/blob/d5371f5d83a446ad5673cbcca3b814b926491f8a/data/Telco-Customer-Churn.csv)（7,043 行、21 列），课程版本待核对。

## 从空目录运行

推荐 Python 3.12。在 Windows PowerShell 中：

```powershell
git clone https://github.com/bingqilin456/TelcoChurn.git
cd TelcoChurn
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts/fetch_data.py
python -m jupyterlab TelcoChurn.ipynb
```

macOS / Linux 将创建和激活环境两行换成 `python3.12 -m venv .venv`、`source .venv/bin/activate`。首次安装和下载需要联网。[下载脚本](scripts/fetch_data.py) 固定上游版本并校验 SHA-256；已有文件不匹配时停止，不覆盖本地修改。

在项目根目录选择当前环境内核，执行 **Restart Kernel and Run All Cells**。每次运行都会更新本地 `figures/fig01_*.png` 至 `fig06_*.png`。要验证而不改源 Notebook，可在激活环境后执行：

```bash
python -m unittest discover -s tests -v
python -m nbconvert --to notebook --execute --ExecutePreprocessor.timeout=180 --output-dir build TelcoChurn.ipynb
```

## 基线怎样读

- **划分**：删除客户标识符，按标签分层留出 20%（1,409 行）。其余 5,634 行做五折验证。数值填补、标准化和类别编码都在每折的 Pipeline 内拟合。
- **模型**：先验基线、逻辑回归、决策树、K 近邻和高斯朴素贝叶斯。比较折外平均精确率（AP）和 ROC-AUC，不以准确率单独判断好坏。
- **决策**：预先指定逻辑回归做演示。损失 = 联系人数 + 5 × 漏报人数；同分客户一起处理，成本相同时优先少联系。

| 开发集折外结果（种子 42） | 联系人数 | 漏报人数 | 精确率 | 召回率 | 示例成本 |
|---|---:|---:|---:|---:|---:|
| 默认阈值 0.5 | 1,241 | 683 | 65.43% | 54.31% | 4,656 |
| 成本阈值约 0.168 | 2,974 | 148 | 45.29% | 90.10% | 3,714 |

降低阈值少漏了 535 人，但要多联系 1,733 人。阈值选择与上表统计用的是同一批折外预测，不能视为独立测试成绩，更不能直接推算真实挽留收益。结果可能随依赖版本略有变化。

## 小组协作

| 工作线 | 下一步 | 验收依据 |
|---|---|---|
| 数据与画像 | 对照原任务书核准数据，补数据字典、清洗依据及高风险群体画像 | 明确缺失含义、分母、样本量，不把相关性写成因果 |
| 建模与验证 | 训练集内网格搜索、类别权重对照、特征消融和误差分析 | 统一折划分，记录参数和波动；冻结方案后仅做一次留出评估 |
| 决策与报告 | 核实成本与触达预算，做敏感性分析，合并原任务书并复跑 | 报告可独立阅读，图表、决策日志和分工与实际工作一致 |

各工作线用短分支提交，合并前由另一人复跑。分析仅使用 NumPy、pandas、Matplotlib、scikit-learn；Jupyter 仅用于运行和导出。不要提交原始数据、课程原件、个人学号、带身份的产物或本机配置。

正式版以老师提供的原始 Notebook 为准，保留题面并填写问题定义、真实分工、至少 5 条实际决策。在本地换用指定种子后从头执行；报告正文 3,000–4,000 字，图表至少 6 张。按 `组号_09_TelcoChurn` 命名，ZIP 仅含同名 Notebook 和 `figures/`，另交导出的 PDF。
