"""
US Electric Distribution Networks - 数据使用示例
展示如何加载、处理和分析电力配电网络数据
"""

import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# ============================================================================
# 示例 1: 加载和查看单个州的电路数据
# ============================================================================

def example_1_load_and_inspect():
    """
    演示如何加载Vermont的电路数据并查看基本信息
    """
    print("=" * 60)
    print("示例 1: 加载Vermont电路数据")
    print("=" * 60)

    # 假设数据已下载到 data/circuits/ 目录
    vt_file = "data/circuits/VT_GMP Distribution Circuits_OK.shp"

    try:
        # 加载shapefile
        vt_circuits = gpd.read_file(vt_file)

        # 查看基本信息
        print(f"\n数据形状: {vt_circuits.shape}")
        print(f"坐标系: {vt_circuits.crs}")
        print(f"\n前5行数据:")
        print(vt_circuits.head())

        # 查看列名
        print(f"\n所有列名:")
        print(vt_circuits.columns.tolist())

        # 查看数据类型
        print(f"\n数据类型:")
        print(vt_circuits.dtypes)

        # 查看空间范围
        bounds = vt_circuits.total_bounds
        print(f"\n空间范围 (minx, miny, maxx, maxy):")
        print(bounds)

    except FileNotFoundError:
        print(f"文件未找到，请先下载数据")
        print("运行: python scripts/main.py -d")


# ============================================================================
# 示例 2: 数据清洗和标准化流程
# ============================================================================

def example_2_data_cleaning():
    """
    演示数据清洗和标准化的完整流程
    """
    print("\n" + "=" * 60)
    print("示例 2: 数据清洗和标准化")
    print("=" * 60)

    # 模拟原始数据
    raw_data = pd.DataFrame({
        'LOCATION': ['Berlin', 'Montpelier', 'Burlington'],
        'DG_KW_TRAN': [2500, 3200, 4100],      # 承载容量 (kW)
        'MAX_KVA_RA': [15000, 18000, 20000],   # 电路额定 (kVA*100)
        'FEEDER_ID': ['F001', 'F002', 'F003'],
        'RATING': ['150A', '200A', '250A']
    })

    print("\n原始数据:")
    print(raw_data)

    # 步骤1: 重命名列
    cleaned_data = raw_data.rename(columns={
        'LOCATION': 'Substation',
        'DG_KW_TRAN': 'HostCap_MW',
        'MAX_KVA_RA': 'CircRat_A',
    })

    # 步骤2: 删除不需要的列
    cleaned_data = cleaned_data.drop(columns=['FEEDER_ID', 'RATING'], errors='ignore')

    # 步骤3: 添加公司和相位信息
    cleaned_data['Company'] = 'Green Mountain Power'
    cleaned_data['Phase'] = 1  # Vermont主要是单相

    # 步骤4: 单位转换
    cleaned_data['HostCap_MW'] = cleaned_data['HostCap_MW'] / 1000  # kW → MW
    cleaned_data['CircRat_A'] = cleaned_data['CircRat_A'] / 100     # 标准化

    # 步骤5: 计算电压（使用简化公式）
    power_factor = 0.95
    cleaned_data['Voltage_kV'] = (
        cleaned_data['HostCap_MW'] * 1e6 /
        (cleaned_data['CircRat_A'] * power_factor) * 1e-3 / 10
    )

    # 电压标准化到最近的标准等级
    voltage_bins = [0.48, 4.00, 4.16, 4.80, 7.20, 8.20, 12.00, 12.47, 13.00, 13.20]
    cleaned_data['Voltage_kV'] = cleaned_data['Voltage_kV'].apply(
        lambda x: min(voltage_bins, key=lambda v: abs(v - x))
    )

    print("\n清洗后的数据:")
    print(cleaned_data)

    return cleaned_data


# ============================================================================
# 示例 3: 相位映射
# ============================================================================

def example_3_phase_mapping():
    """
    演示如何将不同的相位表示法标准化为数字
    """
    print("\n" + "=" * 60)
    print("示例 3: 相位映射和标准化")
    print("=" * 60)

    # 模拟不同州的相位表示
    phase_examples = pd.DataFrame({
        'State': ['MA', 'NY', 'NY', 'NH', 'NH', 'RI', 'CT'],
        'Original_Phase': ['ABC', 'ABCN', 'AB', 'Phase 1', 'A', '[ABC]', 'BC'],
    })

    # 相位映射字典
    phase_mapping = {
        # 单相
        'Phase 1': 1, 'Phase 2': 1, 'Phase 3': 1,
        'A': 1, 'B': 1, 'C': 1,
        # 双相
        'AB': 2, 'BC': 2, 'AC': 2, 'CA': 2,
        'AN': 2, 'BN': 2, 'CN': 2,
        '[AB]': 2, '[BC]': 2, '[AC]': 2,
        # 三相
        'ABC': 3, 'ABCN': 3, 'ACN': 3, 'ABN': 3, 'BCN': 3,
        '[ABC]': 3, '[ABCN]': 3,
    }

    # 应用映射
    phase_examples['Standardized_Phase'] = phase_examples['Original_Phase'].map(phase_mapping)

    print("\n相位标准化示例:")
    print(phase_examples)

    print("\n相位分布统计:")
    print(phase_examples['Standardized_Phase'].value_counts().sort_index())


# ============================================================================
# 示例 4: 电力计算
# ============================================================================

def example_4_electrical_calculations():
    """
    演示电压、电流、功率之间的计算关系
    """
    print("\n" + "=" * 60)
    print("示例 4: 电力参数计算")
    print("=" * 60)

    power_factor = 0.95

    # 示例数据
    examples = [
        {'Phase': 1, 'Power_MW': 2.5, 'Current_A': 150, 'Desc': '单相配电'},
        {'Phase': 3, 'Power_MW': 5.0, 'Current_A': 200, 'Desc': '三相配电'},
        {'Phase': 3, 'Power_MW': 8.2, 'Current_A': 300, 'Desc': '三相主线'},
    ]

    results = []

    for ex in examples:
        phase = ex['Phase']
        P = ex['Power_MW']
        I = ex['Current_A']

        # 计算电压
        if phase == 1:
            V = (P * 1e6) / (I * power_factor) * 1e-3
        else:  # phase == 3
            V = (P * 1e6) / (np.sqrt(3) * I * power_factor) * 1e-3

        results.append({
            '描述': ex['Desc'],
            '相数': phase,
            '功率 (MW)': P,
            '电流 (A)': I,
            '计算电压 (kV)': round(V, 2),
            '功率因数': power_factor
        })

    df_results = pd.DataFrame(results)
    print("\n电压计算结果:")
    print(df_results.to_string(index=False))

    print("\n\n反向计算 - 从电压和功率计算电流:")

    # 示例：已知电压和功率，计算电流
    voltage_examples = [
        {'Phase': 1, 'Power_MW': 2.5, 'Voltage_kV': 12.47},
        {'Phase': 3, 'Power_MW': 5.0, 'Voltage_kV': 13.80},
    ]

    current_results = []

    for ex in voltage_examples:
        phase = ex['Phase']
        P = ex['Power_MW']
        V = ex['Voltage_kV']

        # 计算电流
        if phase == 1:
            I = (P * 1e6) / (V * 1e3 * power_factor)
        else:
            I = (P * 1e6) / (np.sqrt(3) * V * 1e3 * power_factor)

        current_results.append({
            '相数': phase,
            '功率 (MW)': P,
            '电压 (kV)': V,
            '计算电流 (A)': round(I, 2)
        })

    df_current = pd.DataFrame(current_results)
    print(df_current.to_string(index=False))


# ============================================================================
# 示例 5: 空间连接 - 电路与人口普查区域
# ============================================================================

def example_5_spatial_join():
    """
    演示如何将电路数据与人口普查区域进行空间连接
    """
    print("\n" + "=" * 60)
    print("示例 5: 空间连接 - 电路与人口普查区域")
    print("=" * 60)

    # 模拟电路数据（线几何）
    from shapely.geometry import LineString, Point

    circuits = gpd.GeoDataFrame({
        'Circuit_ID': ['C001', 'C002', 'C003'],
        'Company': ['Green Mountain Power'] * 3,
        'HostCap_MW': [2.5, 3.2, 4.1],
        'geometry': [
            LineString([(-72.5, 44.2), (-72.48, 44.22)]),
            LineString([(-72.6, 44.3), (-72.58, 44.32)]),
            LineString([(-72.55, 44.25), (-72.53, 44.27)]),
        ]
    }, crs='EPSG:4326')

    # 模拟人口普查区域数据（多边形）
    from shapely.geometry import Polygon

    census_tracts = gpd.GeoDataFrame({
        'GEOID': ['50001010100', '50001010200'],
        'State': ['Vermont', 'Vermont'],
        'geometry': [
            Polygon([(-72.6, 44.15), (-72.4, 44.15), (-72.4, 44.25), (-72.6, 44.25)]),
            Polygon([(-72.6, 44.25), (-72.4, 44.25), (-72.4, 44.35), (-72.6, 44.35)]),
        ]
    }, crs='EPSG:4326')

    print("\n电路数据:")
    print(circuits[['Circuit_ID', 'Company', 'HostCap_MW']])

    print("\n人口普查区域:")
    print(census_tracts[['GEOID', 'State']])

    # 执行空间连接（将线路关联到它们相交的普查区域）
    joined = gpd.sjoin(circuits, census_tracts, how='left', predicate='intersects')

    print("\n空间连接后的结果:")
    print(joined[['Circuit_ID', 'Company', 'HostCap_MW', 'GEOID', 'State']])

    # 统计每个普查区域的电路数量
    print("\n每个普查区域的电路数量:")
    circuit_count = joined.groupby('GEOID').size()
    print(circuit_count)


# ============================================================================
# 示例 6: 数据统计和可视化
# ============================================================================

def example_6_statistics_and_visualization():
    """
    演示数据统计分析和简单可视化
    """
    print("\n" + "=" * 60)
    print("示例 6: 数据统计分析")
    print("=" * 60)

    # 模拟多州清洗后的数据
    all_circuits = pd.DataFrame({
        'State': ['VT', 'VT', 'MA', 'MA', 'NY', 'NY', 'CT', 'RI'],
        'Company': ['GMP', 'GMP', 'NatGrid', 'Eversource', 'ConEd', 'ConEd', 'Eversource', 'NatGrid'],
        'Phase': [1, 1, 3, 3, 3, 1, 3, 3],
        'HostCap_MW': [2.5, 3.2, 5.0, 4.5, 8.2, 2.1, 6.5, 4.8],
        'CircRat_A': [150, 180, 250, 220, 300, 120, 280, 240],
        'Voltage_kV': [12.47, 12.47, 13.80, 13.20, 27.00, 12.00, 22.80, 13.80],
    })

    # 按州统计
    print("\n按州统计电路数量:")
    print(all_circuits['State'].value_counts())

    print("\n按公司统计:")
    print(all_circuits['Company'].value_counts())

    # 承载容量统计
    print("\n承载容量统计 (MW):")
    print(all_circuits['HostCap_MW'].describe())

    # 按相位分组统计
    print("\n按相位分组的平均承载容量:")
    phase_stats = all_circuits.groupby('Phase')['HostCap_MW'].agg(['count', 'mean', 'std', 'min', 'max'])
    print(phase_stats)

    # 电压等级分布
    print("\n电压等级分布:")
    voltage_dist = all_circuits['Voltage_kV'].value_counts().sort_index()
    print(voltage_dist)

    # 简单可视化示例（不实际运行，只展示代码）
    print("\n\n可视化代码示例:")
    print("""
    import matplotlib.pyplot as plt

    # 创建图表
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))

    # 1. 承载容量直方图
    axes[0, 0].hist(all_circuits['HostCap_MW'], bins=20, edgecolor='black')
    axes[0, 0].set_xlabel('Hosting Capacity (MW)')
    axes[0, 0].set_ylabel('Frequency')
    axes[0, 0].set_title('Distribution of Hosting Capacity')

    # 2. 电压等级分布
    all_circuits['Voltage_kV'].value_counts().sort_index().plot(kind='bar', ax=axes[0, 1])
    axes[0, 1].set_xlabel('Voltage (kV)')
    axes[0, 1].set_ylabel('Count')
    axes[0, 1].set_title('Voltage Level Distribution')

    # 3. 按州的平均承载容量
    all_circuits.groupby('State')['HostCap_MW'].mean().plot(kind='bar', ax=axes[1, 0])
    axes[1, 0].set_xlabel('State')
    axes[1, 0].set_ylabel('Average Hosting Capacity (MW)')
    axes[1, 0].set_title('Average Hosting Capacity by State')

    # 4. 相位分布
    all_circuits['Phase'].value_counts().sort_index().plot(kind='pie', ax=axes[1, 1], autopct='%1.1f%%')
    axes[1, 1].set_title('Phase Distribution')

    plt.tight_layout()
    plt.savefig('circuit_analysis.png', dpi=300)
    plt.show()
    """)


# ============================================================================
# 示例 7: 网络分析概览
# ============================================================================

def example_7_network_analysis_overview():
    """
    展示如何准备数据进行网络分析
    """
    print("\n" + "=" * 60)
    print("示例 7: 网络分析数据准备")
    print("=" * 60)

    print("""
    网络分析流程:

    1. 从线几何创建网络图
       - 节点: 线的端点和交叉点
       - 边: 连接节点的线段

    2. 计算节点属性
       - 度中心性 (Degree Centrality)
       - 介数中心性 (Betweenness Centrality)
       - 接近中心性 (Closeness Centrality)

    3. 计算边属性
       - 长度
       - 方位角
       - 容量

    4. 全局网络指标
       - 平均最短路径
       - 网络密度
       - 分形维度
       - 方位熵

    代码示例:

    import networkx as nx
    import momepy

    # 从GeoDataFrame创建网络图
    G = momepy.gdf_to_nx(circuit_gdf, approach='primal')

    # 计算度中心性
    degree_centrality = nx.degree_centrality(G)

    # 计算介数中心性
    betweenness_centrality = nx.betweenness_centrality(G)

    # 计算平均最短路径
    if nx.is_connected(G):
        avg_shortest_path = nx.average_shortest_path_length(G)

    # 计算网络密度
    density = nx.density(G)

    # 计算分形维度（使用盒计数法）
    # 详见 src/network_metrics.py 中的 fractal_dimension() 函数
    """)


# ============================================================================
# 主函数
# ============================================================================

if __name__ == "__main__":
    print("\n")
    print("=" * 70)
    print("  US Electric Distribution Networks - 数据使用示例")
    print("=" * 70)

    # 运行所有示例
    # example_1_load_and_inspect()  # 需要实际数据文件
    example_2_data_cleaning()
    example_3_phase_mapping()
    example_4_electrical_calculations()
    example_5_spatial_join()
    example_6_statistics_and_visualization()
    example_7_network_analysis_overview()

    print("\n" + "=" * 70)
    print("所有示例运行完成！")
    print("=" * 70)
    print("\n提示:")
    print("- 要下载实际数据，运行: python scripts/main.py -d")
    print("- 要处理数据，运行: python scripts/main.py -p")
    print("- 要分析清洗后的数据，运行: python scripts/main.py")
    print("- 详细文档见: DATASET_STRUCTURE_ANALYSIS.md")
    print("\n")
