# 快速参考指南 - US Electric Distribution Networks

## 🎯 数据集一句话总结

**美国东北部7个州、24家电力公司的配电网络地理空间数据（线路几何+电气参数+人口普查区域关联）**

---

## 📊 数据集规模速览

| 指标 | 数值 |
|-----|------|
| **覆盖州数** | 7 个（ME, VT, NH, MA, RI, CT, NY） |
| **电力公司** | 15+ 家公司 |
| **数据集数量** | 24 个配电网数据集 + 7 个普查区域 |
| **数据格式** | Shapefile (.shp) |
| **坐标系** | EPSG:4326 (WGS84) |
| **几何类型** | LineString (电路), Polygon (普查区) |
| **数据年份** | 2022 |

---

## 🗂️ 核心字段速查表

### 标准化后的电路数据字段

```
Company       [String]   电力公司名称（如: "Green Mountain Power", "National Grid"）
Substation    [String]   变电站名称/位置
Phase         [Integer]  相数：1=单相, 2=双相, 3=三相
HostCap_MW    [Float]    承载容量，单位：MW（兆瓦）
CircRat_A     [Float]    电路额定电流，单位：A（安培）
Voltage_kV    [Float]    电压等级，单位：kV（千伏）
GEOID         [String]   关联的人口普查区域ID（空间连接后）
geometry      [LineString] 配电线路的地理空间几何
```

---

## 🔢 典型数据范围

```python
Phase:        1, 2, 3
HostCap_MW:   0.01 - 50.0 MW
CircRat_A:    50 - 1500 A
Voltage_kV:   0.24, 0.48, 4.0-4.8, 7.2-8.2, 12.0-13.8, 22.8-27.0, 34.5-38.0 kV
```

---

## 📂 数据集清单

### Vermont (1)
```
VT_GMP - Green Mountain Power
```

### Rhode Island (1)
```
RI - National Grid Combined
```

### Connecticut (2)
```
CT_United     - United Illuminating
CT_Eversource - Eversource Energy
```

### Maine (2)
```
ME_CMP1 - Central Maine Power Phase 1&2
ME_CMP3 - Central Maine Power Phase 3
```

### New Hampshire (3)
```
NH_Liberty1   - Liberty Utilities (1&2 Phase)
NH_Liberty3   - Liberty Utilities (3 Phase)
NH_Eversource - Eversource Energy
```

### Massachusetts (4)
```
MA_UnitMaOH - United MA Overhead
MA_UnitMaUG - United MA Underground
MA_NatGrid3 - National Grid
MA_WMA      - Eversource West MA
MA_EMA      - Eversource East MA
```

### New York (10)
```
NY_CenHud12        - Central Hudson (1&2 Phase)
NY_CenHud3         - Central Hudson (3 Phase)
NY_ConEd12         - Con Edison (1&2 Phase)
NY_ConEd3          - Con Edison (3 Phase)
NY_AvGriH          - Avangrid (Hosting Capacity)
NY_AvGriNoH        - Avangrid (Non-Hosting)
NY_NatGridHC       - National Grid (Feeder Level HC)
NY_NatGridprimary  - National Grid (Primary Level)
NY_ORU1            - Orange & Rockland (1&2 Phase)
NY_ORU3            - Orange & Rockland (3 Phase)
```

---

## 🧮 关键计算公式

### 电压计算（从功率和电流）

**单相 (Phase = 1)**
```
V(kV) = [P(MW) × 10⁶] / [I(A) × 0.95] × 10⁻³
```

**三相 (Phase = 3)**
```
V(kV) = [P(MW) × 10⁶] / [√3 × I(A) × 0.95] × 10⁻³
```

### 电流计算（从功率和电压）

**单相**
```
I(A) = [P(MW) × 10⁶] / [V(kV) × 10³ × 0.95]
```

**三相**
```
I(A) = [P(MW) × 10⁶] / [√3 × V(kV) × 10³ × 0.95]
```

**功率因数**: 0.95（默认）

---

## 📝 数据样本示例

### 样本1：Vermont电路（处理后）
```json
{
  "Company": "Green Mountain Power",
  "Substation": "Berlin",
  "Phase": 1,
  "HostCap_MW": 2.5,
  "CircRat_A": 150.0,
  "Voltage_kV": 12.47,
  "GEOID": "50023070100",
  "geometry": "LINESTRING(-72.57 44.26, -72.55 44.28)"
}
```

### 样本2：Massachusetts电路（三相）
```json
{
  "Company": "National Grid",
  "Substation": "Cambridge",
  "Phase": 3,
  "HostCap_MW": 5.0,
  "CircRat_A": 220.0,
  "Voltage_kV": 13.80,
  "GEOID": "25017070201",
  "geometry": "LINESTRING(-71.12 42.37, -71.10 42.39)"
}
```

### 样本3：New York电路（高压三相）
```json
{
  "Company": "Con Edison",
  "Substation": "Bronx-3",
  "Phase": 3,
  "HostCap_MW": 8.2,
  "CircRat_A": 300.0,
  "Voltage_kV": 27.00,
  "GEOID": "36005000100",
  "geometry": "LINESTRING(-73.92 40.85, -73.90 40.87)"
}
```

---

## 🚀 快速开始命令

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 下载数据（~500MB）
python scripts/main.py -d

# 3. 处理和清洗数据
python scripts/main.py -p

# 4. 仅分析已清洗的数据
python scripts/main.py

# 5. 查看示例代码
python EXAMPLE_USAGE.py
```

---

## 📐 相位映射速查

| 原始值 | 标准化 | 说明 |
|-------|--------|------|
| Phase 1, A, B, C | 1 | 单相 |
| AB, BC, AC, AN, BN, CN | 2 | 双相 |
| ABC, ABCN, ACN, ABN, BCN | 3 | 三相 |

---

## 🎨 电压等级分类

| 等级 | 电压(kV) | 用途 |
|------|---------|------|
| 低压 | 0.24, 0.48 | 居民配电 |
| 中压 | 4.0 - 8.2 | 商业配电 |
| 配电主线 | 12.0 - 13.8 | 主配电干线 |
| 高压配电 | 22.8 - 38.0 | 工业/大型负载 |

---

## 📊 可用分析类型

### 1. 电力系统分析
- ✅ 承载容量评估
- ✅ 电压降计算
- ✅ 负载均衡分析
- ✅ 分布式发电接入点分析

### 2. 空间分析
- ✅ 人口普查区域电网覆盖
- ✅ 配电网络拓扑
- ✅ 地理可达性分析
- ✅ 空间密度计算

### 3. 网络分析
- ✅ 度中心性/介数中心性/接近中心性
- ✅ 平均最短路径长度
- ✅ 网络密度和连通性
- ✅ 分形维度（盒计数法）
- ✅ 方位熵（网络方向性）

### 4. 统计分析
- ✅ 分布拟合（lognorm, pareto, weibull等）
- ✅ 描述性统计
- ✅ 相关性分析
- ✅ 多维度分组聚合

---

## 📦 输出文件

```
results/
  ├── goodfit_summary.csv         # 分布拟合统计
  └── goodfit_plots.png           # 分布拟合可视化

output/plots/
  ├── hosting_capacity_histograms.pdf
  ├── voltage_histograms.pdf
  ├── circuit_rating_histograms.pdf
  ├── plot_utility_lines.pdf
  └── plot_merged_utility_lines.pdf
```

---

## 🔧 数据处理流程图

```
原始Shapefile
    ↓
[加载] load_circuit_data()
    ↓
[清洗] clean_XX_circuit_data()
  • 重命名列
  • 删除无用字段
  • 填充缺失值
    ↓
[标准化] map_phase_values()
  • 相位映射 (1/2/3)
    ↓
[计算] calculate_voltage() / calculate_circuit_rating()
  • 电压/电流/功率计算
  • 单位转换 (kW→MW)
    ↓
[空间连接] spatial_join_with_census()
  • 关联人口普查区域
  • 添加GEOID
    ↓
[网络分析] network_metrics.py
  • 分形维度
  • 拓扑指标
  • 中心性度量
    ↓
[可视化] visualization.py
  • PDF图表
  • 统计图
    ↓
输出结果 (CSV + PDF + PNG)
```

---

## 💾 数据源

**Harvard Dataverse (开放获取)**

```
普查数据:   https://doi.org/10.7910/DVN/XZBDDR
电路数据:   https://doi.org/10.7910/DVN/HSHLLT
清洗数据:   https://doi.org/10.7910/DVN/8Z4JRD
分析结果:   https://doi.org/10.7910/DVN/PPL4JZ
```

---

## ⚖️ 许可证

**CC BY 4.0** - 自由使用，需注明出处

---

## 🔗 相关文档

- **完整分析**: `DATASET_STRUCTURE_ANALYSIS.md`
- **代码示例**: `EXAMPLE_USAGE.py`
- **项目README**: `README.md`
- **配置文件**: `config.yaml`

---

## 📞 常见问题

**Q: 数据集有多大？**
A: 原始Shapefile约500MB，处理后约300MB

**Q: 需要什么Python版本？**
A: Python 3.10+

**Q: 主要依赖是什么？**
A: GeoPandas, Pandas, NetworkX, Momepy

**Q: 数据更新频率？**
A: 当前是2022年快照，由电力公司不定期更新

**Q: 可以用于商业项目吗？**
A: 可以，遵循CC BY 4.0许可，需注明出处

**Q: 如何处理缺失值？**
A: 脚本自动填充（同变电站前后值填充，或使用默认值）

**Q: 所有州的数据格式一样吗？**
A: 原始格式不同，但处理后统一为标准格式

---

*快速参考指南 v1.0 - 2025*
