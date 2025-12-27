# US Electric Distribution Networks - 数据集结构完整分析

## 📊 数据集概述

这是一个关于**美国东北部7个州电力配电网络**的地理空间数据集，涵盖了24家电力公司的配电线路信息和人口普查区域数据。

### 涵盖区域
- **Maine (ME)** - 缅因州
- **Vermont (VT)** - 佛蒙特州
- **New Hampshire (NH)** - 新罕布什尔州
- **Massachusetts (MA)** - 马萨诸塞州
- **Rhode Island (RI)** - 罗德岛州
- **Connecticut (CT)** - 康涅狄格州
- **New York (NY)** - 纽约州

---

## 📁 数据集结构

### 1. 人口普查区域数据 (Census Tracts)

**文件格式**: Shapefile (.shp)
**文件数量**: 7个（每州一个）
**坐标系**: EPSG:4326 (WGS84)

#### 文件列表
```
tl_2022_23_tract.shp  # Maine
tl_2022_44_tract.shp  # Rhode Island
tl_2022_09_tract.shp  # Connecticut
tl_2022_33_tract.shp  # New Hampshire
tl_2022_36_tract.shp  # New York
tl_2022_50_tract.shp  # Vermont
tl_2022_25_tract.shp  # Massachusetts
```

#### 主要字段
- **GEOID**: 普查区域唯一标识符（州+县+区域代码）
- **Geometry**: 多边形几何数据（普查区域边界）
- 其他人口统计信息字段

---

### 2. 电路配电数据 (Circuit Distribution Data)

**文件格式**: Shapefile (.shp)
**文件数量**: 24个数据集（来自不同电力公司）
**坐标系**: EPSG:4326 (WGS84)
**几何类型**: LineString (线几何)

#### 电力公司分布

##### Vermont (1个数据集)
- **VT_GMP**: Green Mountain Power 配电线路

##### Rhode Island (1个数据集)
- **RI**: National Grid 合并数据

##### Connecticut (2个数据集)
- **CT_United**: CT United Illuminating
- **CT_Eversource**: Eversource Energy

##### Maine (2个数据集)
- **ME_CMP3**: Central Maine Power Phase 3
- **ME_CMP1**: Central Maine Power Phase 1&2

##### New Hampshire (3个数据集)
- **NH_Liberty1**: Liberty Utilities (单相和双相)
- **NH_Liberty3**: Liberty Utilities (三相)
- **NH_Eversource**: Eversource Energy

##### Massachusetts (4个数据集)
- **MA_UnitMaOH**: UnitedMa 架空线路
- **MA_UnitMaUG**: UnitedMa 地下线路
- **MA_NatGrid3**: National Grid
- **MA_WMA**: Eversource 西马萨诸塞
- **MA_EMA**: Eversource 东马萨诸塞

##### New York (10个数据集)
- **NY_CenHud12**: Central Hudson 1&2相
- **NY_CenHud3**: Central Hudson 3相
- **NY_ConEd12**: Con Edison 1&2相
- **NY_ConEd3**: Con Edison 3相
- **NY_AvGriH**: Avangrid 承载容量线路
- **NY_AvGriNoH**: Avangrid 非承载容量线路
- **NY_NatGridHC**: National Grid 本地馈线承载容量
- **NY_NatGridprimary**: National Grid 主线承载容量
- **NY_ORU1**: Orange & Rockland 1&2相
- **NY_ORU3**: Orange & Rockland 3相

---

## 🔑 核心数据字段（标准化后）

处理后的所有电路数据都包含以下标准化字段：

### 基础信息字段
| 字段名 | 数据类型 | 说明 | 单位 |
|--------|---------|------|------|
| **Company** | String | 电力公司名称 | - |
| **Substation** | String | 变电站名称/位置 | - |
| **GEOID** | String | 关联的人口普查区域ID | - |

### 电力特性字段
| 字段名 | 数据类型 | 说明 | 单位 | 典型范围 |
|--------|---------|------|------|----------|
| **Phase** | Integer | 相数 (1/2/3) | - | 1, 2, 3 |
| **HostCap_MW** | Float | 承载容量 | MW | 0.01 - 50 |
| **CircRat_A** | Float | 电路额定电流 | Amperes | 50 - 1500 |
| **Voltage_kV** | Float | 电压等级 | kV | 0.24 - 38.0 |

### 几何字段
| 字段名 | 数据类型 | 说明 |
|--------|---------|------|
| **geometry** | LineString | 配电线路的地理空间几何 |

---

## 📐 电压等级标准化

系统将电压映射到以下标准等级（kV）：

```
低压配电: 0.24, 0.48
中压配电: 4.00, 4.16, 4.80, 7.20, 8.20
配电主线: 12.00, 12.47, 13.00, 13.20, 13.80
高压配电: 22.80, 23.00, 27.00, 34.50, 38.00
```

---

## 🔄 相位映射规则

### 单相 (Phase = 1)
- Phase 1, Phase 2, Phase 3
- A, B, C

### 双相 (Phase = 2)
- AB, BC, AC, CA
- AN, BN, CN (相-中性线)

### 三相 (Phase = 3)
- ABC, ABCN
- ACN, ABN, BCN
- 所有三相组合

---

## 💡 数据处理流程

```
原始数据 (Raw Shapefiles)
    ↓
1. 加载数据 (Load)
    ├─ 加载7个州的人口普查区域
    └─ 加载24个电路数据集
    ↓
2. 数据清洗 (Clean)
    ├─ 重命名列为标准字段名
    ├─ 删除不必要的列
    ├─ 填充缺失值
    └─ 州特定清洗规则
    ↓
3. 字段计算 (Calculate)
    ├─ 标准化相位值 (1/2/3)
    ├─ 计算/估算电压 (kV)
    ├─ 计算电路额定值 (A)
    └─ 单位转换 (kW→MW, kVA→MW)
    ↓
4. 空间连接 (Spatial Join)
    └─ 将电路与人口普查区域关联
    ↓
5. 网络分析 (Network Analysis)
    ├─ 计算分形维度
    ├─ 网络拓扑指标
    ├─ 方位熵
    └─ 中心性度量
    ↓
6. 可视化与结果 (Visualization)
    ├─ 生成PDF图表
    ├─ 导出CSV结果
    └─ 统计分析
```

---

## 📊 数据样本示例

### 示例 1: Vermont 电路数据 (处理前)

```python
# 原始VT数据字段
{
    'FEEDER_ID': 'F123',           # 馈线ID
    'LOCATION': 'Berlin',          # 变电站位置
    'DG_KW_TRAN': 2500,           # 承载容量 (kW)
    'MAX_KVA_RA': 15000,          # 电路额定 (kVA*100)
    'RATING': '150A',             # 额定值
    'REMAINING_': 1200,           # 剩余容量
    'geometry': LineString(...)    # 线几何
}
```

### 处理后 (标准化)

```python
{
    'Company': 'Green Mountain Power',
    'Substation': 'Berlin',
    'Phase': 1,
    'HostCap_MW': 2.5,            # kW → MW
    'CircRat_A': 150.0,           # 标准化
    'Voltage_kV': 12.47,          # 计算得出
    'GEOID': '50023070100',       # 空间连接
    'geometry': LineString(...)
}
```

---

### 示例 2: Massachusetts 电路数据 (National Grid)

```python
# 原始MA数据 (处理前)
{
    'OBJECTID': 12345,
    'Voltage': '13.8 kV',
    'MaxHC': 3.5,                 # MW
    'Phases': 'ABC',              # 三相
    'Substation': 'Cambridge',
    'Planning_A': 'Zone 1',
    'Shape_Leng': 1234.56,
    'geometry': LineString(...)
}

# 处理后
{
    'Company': 'National Grid',
    'Substation': 'Cambridge',
    'Phase': 3,                   # ABC → 3
    'HostCap_MW': 3.5,
    'Voltage_kV': 13.80,          # 标准化
    'CircRat_A': 150.7,           # 计算: MW→A
    'GEOID': '25017070201',
    'geometry': LineString(...)
}
```

---

### 示例 3: New York 电路数据 (Con Edison)

```python
# NY Con Edison 3相数据
{
    'OBJECTID_1': 7890,
    'VOLTAGE_KV': 27.0,
    'HOSTING_CA': 8.2,            # MW
    'CIRCUIT_RA': 175,            # Amperes
    'PHASE': 'ABCN',
    'SUBSTATION': 'Bronx-3',
    'geometry': LineString(...)
}

# 处理后
{
    'Company': 'Con Edison',
    'Substation': 'Bronx-3',
    'Phase': 3,                   # ABCN → 3
    'HostCap_MW': 8.2,
    'CircRat_A': 175.0,
    'Voltage_kV': 27.00,
    'GEOID': '36005000100',
    'geometry': LineString(...)
}
```

---

## 🧮 计算公式

### 1. 电压计算（从功率和电流）

**单相**:
```
V (kV) = P (MW) × 10⁶ / (I × PF) × 10⁻³
```

**三相**:
```
V (kV) = P (MW) × 10⁶ / (√3 × I × PF) × 10⁻³
```
其中: PF = 功率因数 = 0.95

### 2. 电流计算（从功率和电压）

**单相**:
```
I (A) = P (MW) × 10⁶ / (V × PF)
```

**三相**:
```
I (A) = P (MW) × 10⁶ / (√3 × V × PF)
```

### 3. 单位转换

```python
kW → MW:  value / 1000
kVA → MW: value / 1000 × PF
kVA → A:  value / voltage
```

---

## 📈 网络分析指标

处理后的数据支持以下网络拓扑分析：

### 节点级指标
- **度中心性** (Degree Centrality)
- **介数中心性** (Betweenness Centrality)
- **接近中心性** (Closeness Centrality)
- **直线性中心性** (Straightness Centrality)

### 全局网络指标
- **平均最短路径长度** (Average Shortest Path)
- **连通性** (Connectivity)
- **同配性** (Assortativity)
- **网络密度** (Density)
- **分形维度** (Fractal Dimension) - 盒计数法
- **方位熵** (Orientation Entropy)

### 空间统计
- **平均线段长度** (Average Segment Length)
- **交叉点密度** (Density of Intersections)
- **线段密度** (Density of Segments)
- **平均交叉连通性** (Average Intersection Connectivity)

---

## 📂 输出文件示例

### 1. 统计摘要 (results/goodfit_summary.csv)

```csv
Variable,Best Fit Distribution,Parameters,p-value
avg_shortest_path,lognorm,"(1.175, 0.982, 1.252)",7.89e-24
connectivity,pareto,"(10.530, -655.647, 656.647)",0.000224
density,lognorm,"(1.105, 0.000234, 0.00340)",4.05e-17
fractality,t,"(2.921, 1.142, 0.054)",0.0283
entropy,lognorm,"(0.805, -0.0085, 0.183)",0.000111
```

### 2. 可视化输出 (output/plots/)

- **hosting_capacity_histograms.pdf** - 各州承载容量分布
- **voltage_histograms.pdf** - 电压等级分布
- **circuit_rating_histograms.pdf** - 电路额定电流分布
- **plot_utility_lines.pdf** - 各公司线路地图
- **plot_merged_utility_lines.pdf** - 合并网络地图

---

## 🔍 数据质量与特点

### 数据覆盖范围
- **总州数**: 7
- **电力公司数**: 15+
- **数据集数量**: 24
- **线路总长度**: 数千公里
- **人口普查区域**: 数千个

### 数据分辨率
- **空间分辨率**: 高精度GPS坐标 (WGS84)
- **时间快照**: 2022年数据
- **线段粒度**: 单个配电线段级别

### 特殊处理

#### Vermont 数据
- 需要几何调整（缩放+平移到州边界）
- 默认单相系统
- kW转MW，kVA标准化

#### Rhode Island 数据
- 来自National Grid的预合并数据
- 已包含电压信息
- 需要相位映射

#### New York 数据
- 多公司数据（5家公司）
- 分单相/双相和三相数据集
- 需要合并和统一处理

#### Massachusetts 数据
- 区分架空(OH)和地下(UG)线路
- 多个Eversource区域（WMA/EMA）
- 需要电压和电流计算

---

## 🚀 使用场景

### 1. 电网分析
- 承载容量评估
- 电压降计算
- 负载均衡分析

### 2. 空间分析
- 人口普查区域的电网覆盖
- 配电网络拓扑
- 地理可达性分析

### 3. 可再生能源规划
- 分布式发电接入点
- 太阳能/风能容量评估
- 微电网设计

### 4. 网络韧性研究
- 故障传播模拟
- 关键节点识别
- 冗余度分析

---

## 📚 数据源

**主要数据仓库**: Harvard Dataverse

```
人口普查数据: doi:10.7910/DVN/XZBDDR
电路数据:     doi:10.7910/DVN/HSHLLT
清洗后数据:   doi:10.7910/DVN/8Z4JRD
分析结果:     doi:10.7910/DVN/PPL4JZ
```

---

## ⚖️ 许可证

**Creative Commons Attribution 4.0 International (CC BY 4.0)**

- ✅ 可商用
- ✅ 可修改
- ✅ 可分发
- ⚠️ 需注明出处

---

## 📞 技术细节

### 依赖库
- **GeoPandas 0.14.4** - 地理空间数据处理
- **Pandas 2.3.1** - 数据框操作
- **NetworkX 3.2.1** - 网络图分析
- **Momepy 0.6.0** - 城市形态分析
- **Shapely 2.1.1** - 几何操作

### Python版本
- Python 3.10+

### 数据规模
- **原始文件**: ~500 MB (Shapefiles)
- **处理后**: ~300 MB (标准化格式)
- **结果文件**: ~10 MB (CSV/PNG/PDF)

---

## 📝 总结

这是一个**高质量、标准化的电力配电网络地理空间数据集**，具有以下特点：

✅ **覆盖全面**: 美国东北部7州，24个数据集
✅ **标准化**: 统一的字段命名和数据格式
✅ **多维度**: 包含电气参数、空间信息、网络拓扑
✅ **可计算**: 支持电压、电流、容量计算
✅ **可分析**: 集成网络分析和统计建模
✅ **开源友好**: CC BY 4.0许可，完整文档

**适用于**: 电力系统分析、城市规划、可再生能源研究、网络科学、地理信息系统应用

---

*文档生成时间: 2025*
*版本: 1.0*
