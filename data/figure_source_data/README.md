# 旧图绘图源数据

本目录按已有图的分图整理 Excel 与 CSV；`Fig1.xlsx` 仅作为格式参照，其数据未用于本目录。

- 11 张已有图的绘图数据已补齐，并附原 PNG/PDF。
- 另提供 `combined_external_validation_k1000` 四分图的源数据；该图由原脚本定义，但没有跟踪的原成图。
- [图与数据索引](00_图与数据索引.xlsx)列出每图对应工作簿。各表的 a/b/c/d 对应原面板；箱线图另有统计表。
- [核对结果](检查结果.json)记录 Excel 单元格回读、城市距离、历史分组与旧统计结果的校验。

原始历史工作簿及从副本生成的五类互动工作簿在 `input_workbooks/`。原结果表保存在 `source_tables/`，原绘图脚本保存在 `plotting_code/`。新增的城市对总表包含 K=200/500/1000、历史城市名、国家、直接联系和共同政权标签。

## 已验证

130 城市，每个 K 有 8,385 个无序城市对。直接联系 1,848 对，共同政权 1,880 对；五类互动依次有 1,814、13、23、1,809、43 对（类别可重叠）。诊断图沿用历史工作簿的国家标签，同国 182 对，不能替换为 ISO 映射的 180 对。

箱须遵循原脚本的 5/95 百分位规则。K1000 文化图含 4,693 对城市，按原函数、9999 次置换、随机种子 20260803 重算得到 Spearman rho=-0.4433247195366277，双侧 P=0.0001。其他回归柱高和检验值沿用已保存结果，本次未重新拟合所有模型。

## 重建数据包

```bash
python3 -m venv .venv-source-data
.venv-source-data/bin/pip install -r data/figure_source_data/requirements.txt
PCL_OUTPUT=/tmp/pcl-figure-source-rebuilt .venv-source-data/bin/python data/figure_source_data/organize_complete_figures.py
```

脚本优先使用本目录附带的输入表和代码。输出到指定的新目录，同时生成 ZIP；原始输入工作簿不被覆盖。各图中的 PNG/PDF 是已有成图副本，数据重建不等于重新运行所有绘图脚本。

输入历史工作簿 SHA-256：`26a8b12787646e5a7dbfe0597e711f5bc23ea77171ee1ab3ac1b414104fbffba`。
