# TelcoChurn · 电信用户流失预测

[![Baseline](https://github.com/bingqilin456/TelcoChurn/actions/workflows/baseline.yml/badge.svg)](https://github.com/bingqilin456/TelcoChurn/actions/workflows/baseline.yml)

如果每次联系都要花钱，而漏掉一位流失客户的损失更大，应该优先联系哪些人？[开发 Notebook](TelcoChurn.ipynb) 从客户合同、在网时长和服务信息出发，比较流失风险排序，并用一组假设成本演示阈值决策。

## 最终版代码页

[TelcoChurn_final.ipynb](TelcoChurn_final.ipynb) 是从正式工作稿抽取并去除姓名、学号等身份信息的最终版代码页，保留随机森林、留出集一次评估、成本阈值、敏感性分析和用户画像。公开版使用 `RANDOM_STATE = 42` 复现流程；正式本地工作稿使用组长学号，匿名公开版不包含正式报告或实名材料。

当前是项目 09 的**可复现开发基线**，不是最终报告。按老师的《09_TelcoChurn_项目任务书》组织模块 0–13，使用[任务书指定的 CSV](https://github.com/treselle-systems/customer_churn_analysis/blob/6cac1315cf324030e0715ce7391097a9bf97195f/WA_Fn-UseC_-Telco-Customer-Churn.csv)（7,043 行、21 列）。原件和个人工作副本不进公开仓库。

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

在项目根目录选择当前环境内核，执行 **Restart Kernel and Run All Cells**。每次运行会更新本地 `figures/`：01–06 是单独解读的探索图，07–10 分别是模型对比、诊断曲线、成本对照和误差分析。要验证而不改源 Notebook，可在激活环境后执行：

```bash
python -m unittest discover -s tests -v
python -m nbconvert --to notebook --execute --ExecutePreprocessor.timeout=180 --output-dir build TelcoChurn.ipynb
```

## 使用老师的原任务书

将未改动的原件放到 `references/09_TelcoChurn_项目任务书.ipynb`，保留上一步下载的 `data/`。在仓库根目录执行：

```bash
python scripts/prepare_workbook.py
python -m jupyterlab work/09_TelcoChurn_项目任务书.ipynb
```

脚本把各模块实验放回原任务书，保留原 Markdown 与三个填写区，已有工作副本时拒绝覆盖。后续在 `work/` 中编辑和运行，图片写入 `work/figures/`。开发版文字对应种子 42；更换种子后需根据实际结果重写分析，不要把示例数值当成正式结论。

## 基线怎样读

- **划分**：删除客户标识符，按标签分层留出 20%（1,409 行）。其余 5,634 行做五折验证。数值填补、标准化和类别编码都在每折的 Pipeline 内拟合。
- **模型**：先验基线、逻辑回归、K 近邻、高斯朴素贝叶斯和随机森林。报告每折 AP、ROC-AUC 及均值 ± 标准差。逻辑回归 AP 为 0.6614 ± 0.0193，先验基线为 0.2654 ± 0.0001。
- **验证**：逻辑回归的 8 组网格搜索未超过默认参数。按顺序加入服务数、首年标记、月付费用交互，平均 AP 依次从 0.6614 变为 0.6615、0.6639、0.6636。保留原始特征作对照，不将小幅变化解读为稳定提升。
- **决策**：预先指定逻辑回归做演示。损失 = 联系人数 + 5 × 漏报人数；同分客户一起处理，成本相同时优先少联系。

| 开发集折外结果（种子 42） | 联系人数 | 漏报人数 | 精确率 | 召回率 | 示例成本 |
|---|---:|---:|---:|---:|---:|
| 默认阈值 0.5 | 1,241 | 683 | 65.43% | 54.31% | 4,656 |
| 成本阈值约 0.168 | 2,974 | 148 | 45.29% | 90.10% | 3,714 |

降低阈值少漏了 535 人，但要多联系 1,733 人。阈值选择与上表统计用的是同一批折外预测，不能视为独立测试成绩，更不能直接推算真实挽留收益。各模型与消融配置采用同折配对差值比较；结果可能随依赖版本略有变化。

**评估边界**：种子 42 的留出集未用于本次实验。换用组长学号后重新划分，新留出集可能包含这次开发集里已分析过的客户。正式报告需说明重叠风险，不把换种子后的结果称作全新外部验证。

## 小组协作

| 工作线 | 下一步 | 验收依据 |
|---|---|---|
| A · 数据与流程 | 牵头填写问题定义，复核字典、缺失与异常策略 | 将划分和可复用的预处理管道交给 C，核对没有提前拟合 |
| B · 探索与特征 | 逐图复核分母、样本量与业务解释，提出候选特征 | 交付 6 张以上探索图和特征定义，由 C 验证贡献 |
| C · 实验与诊断 | 复核逐折成绩、调参、消融和误差画像 | 明确阈值成本与触达预算，冻结方案后仅做一次留出评估 |

各工作线用短分支提交，合并前由另一人复跑。分析仅使用 NumPy、pandas、Matplotlib、scikit-learn；Jupyter 仅用于运行和导出。不要提交原始数据、课程原件、个人学号、带身份的产物或本机配置。

正式版保留题面，在原填写区依次完成问题定义、真实分工、至少 5 条实际决策。以组长学号为随机种子从头执行，核对中文图表、3,000–4,000 字正文及反思。小组另保留至少 3 次有意义的过程记录，答辩每人准备回答问题。

- `组号_选题9_TelcoChurn.zip`：根目录仅含 `09_TelcoChurn_项目任务书.ipynb` 和 `figures/`。
- `组号_选题9_TelcoChurn.pdf`：从最终执行的 Notebook 导出，单独提交，不放入 ZIP。
