# Bi-LSTM深度学习模型在功率模块寿命预测中的应用软件 | Bi-LSTM Power Module Life Prediction

一款基于 Bi-LSTM（双向长短期记忆网络）的功率模块剩余寿命预测与健康管理软件，集成数据采集、数据预处理、模型训练、寿命预测、故障预警与可视化展示，为船舶岸电、轨道交通牵引、风电变流器、数据中心 UPS 等场景提供一站式预测性维护解决方案 ⚡


## 🌟 项目核心亮点
- 🔹 **高精度寿命预测**：双向 LSTM + 注意力机制 + 多尺度特征融合，同时捕捉时间序列中的过去与未来信息，输出功率模块剩余使用寿命（RUL）及置信区间
- 🔹 **全流程数据治理**：支持 PLC / OPC UA / IoT 多源采集，3σ 异常剔除、DTW 时间对齐、时域 / 频域 / 统计特征工程与 Min-Max 归一化
- 🔹 **实时状态监测**：毫秒级监测电压、电流、温度、声发射等关键参数，仪表盘 + 热力图 + 声学频谱多维度呈现
- 🔹 **多级故障预警**：按 RUL 分级预警（一级 RUL<72h、二级 RUL<24h），结合故障树分析（FTA）与相似案例推荐定位根因
- 🔹 **模型持续进化**：在线学习增量训练、迁移学习小样本适配、动态特征选择，模型不随工况变化而过时
- 🔹 **维护决策支持**：动态维护策略、备件需求预测、维护记录全生命周期追溯


## 核心技术栈
- **深度学习**：TensorFlow / Keras（Bi-LSTM、注意力机制、Dropout、L2 正则化）
- **编程语言**：Python（核心算法），辅以 Go / Rust / C++ / JavaScript / Solidity / VHDL / Dart 扩展模块
- **数据处理**：Pandas、NumPy、Scikit-learn
- **可视化与界面**：Matplotlib、Seaborn、Tkinter
- **Web 服务**：Flask、Flask-JWT-Extended、Flask-Limiter、Flasgger
- **数据库**：SQLite（本地）/ MySQL / PostgreSQL（生产）
- **部署**：边缘-云端协同（Docker / Kubernetes）


## 功能特性
### 核心功能 🚀
- 📥 **数据采集**：多源异构数据融合，支持断点续传、实时校验、多级存储（时序库 + 关系库）
- 🧹 **数据预处理**：缺失值插补、异常值检测、DTW 对齐、特征提取与归一化
- 🧠 **Bi-LSTM 模型**：前向 / 后向 LSTM 双向提取特征，注意力权重动态分配，全局 + 局部多尺度特征融合
- 🏋️ **训练策略**：Adam + 学习率 Warmup 余弦衰减、Dropout(0.3) + L2(λ=0.01)、早停（连续 10 epoch 无下降）
- 📊 **评估验证**：RMSE / MAE / R² 多指标评价，5 折交叉验证，与传统 LSTM / GRU / SVM 对比实验
- 📈 **可视化看板**：实时参数仪表盘、设备健康热力图、声学信号频谱图
- 🚨 **故障预警**：多级预警推送（邮件 / 短信 / 弹窗）、故障树图谱、相似案例推荐
- 🛠️ **维护决策**：维护策略优化、备件库存预测、维护记录追溯

### 进阶功能 ⭐
- 🔄 **在线学习**：冻结底层 LSTM、微调全连接层，按日增量更新模型
- 🧩 **迁移学习**：预训练模型迁移至新型号功率模块，训练数据需求从 1000+ 条降至 200 条以内
- 🎯 **动态特征选择**：按启动 / 稳态 / 预警阶段自动切换特征组合
- 🌐 **系统交互**：多级角色权限（管理员 / 工程师 / 操作员）、响应式界面与移动端适配、多语言国际化


## 🚀 快速开始
### 1. 克隆仓库
```bash
git clone https://github.com/daodiaoren-tlh/Bi-LSTM-Power-Module-Life-Prediction.git
cd Bi-LSTM-Power-Module-Life-Prediction
```

### 2. 环境要求
- Python 3.10 及以上
- 安装依赖：
```bash
pip install tensorflow pandas numpy scikit-learn matplotlib seaborn flask flask-jwt-extended flask-limiter flasgger
```

### 3. 启动方式
```bash
# 模型训练 / 寿命预测示例（读取包含 voltage、current、temperature、acoustic、remaining_life 字段的 CSV）
python main.py

# 图形界面（Tkinter + Matplotlib）
python app.py

# 预测服务 REST API（Flask）
python api.py
```


## 文件结构
```
Bi-LSTM-Power-Module-Life-Prediction/
├─ main.py                      # 数据预处理 + Bi-LSTM 模型训练 / 预测入口
├─ app.py                       # Tkinter 图形界面（数据采集、模型训练、寿命预测）
├─ api.py                       # Flask 预测服务 API（JWT 认证、限流、Swagger 文档）
├─ data_collector.py            # 多源数据采集
├─ data_quality_checker.py      # 数据质量校验
├─ anomaly_detector.py          # 异常检测
├─ life_predictor.py            # 剩余寿命预测
├─ health_scorer.py             # 健康指数（HI）计算
├─ alarm_system.py              # 多级故障预警
├─ uncertainty_visualizer.py    # 预测不确定性 / 置信区间可视化
├─ visualization.py             # 折线图、热力图、频谱图等可视化
├─ realtime_dashboard.py        # 实时监测仪表盘
├─ explainer.py                 # 注意力权重与可解释性分析
├─ model_manager.py             # 模型版本与生命周期管理
├─ model_serving.py             # 模型推理服务
├─ model_optimizer.py           # 模型压缩与优化
├─ model_diagnostic.py          # 模型诊断
├─ auto_retrain.py              # 自动重训练
├─ distributed_trainer.py       # 分布式训练
├─ report_generator.py          # 健康评估报告生成
├─ prediction_validator.py      # 预测结果校验
├─ edge_computing.py            # 边缘计算
├─ cloud_sync.py                # 云端同步
├─ industrial_integration.py    # 工业系统集成
├─ plc_interface.py             # PLC 接口
├─ mobile_api.py                # 移动端接口
├─ mobile_app/lib/main.dart     # 移动端 App（Flutter）
├─ i18n.py                      # 多语言支持
├─ prediction_engine.h          # 预测引擎头文件
├─ embedded_interface.h         # 嵌入式接口头文件
├─ api/main.go                  # Go 语言 API 模块
├─ data_collector.rs            # Rust 数据采集模块
├─ digital_twin.js              # 数字孪生
├─ iot_integration.js           # IoT 集成
├─ wasm_predict.js              # WebAssembly 边缘推理
├─ fpga_accelerator.vhd         # FPGA 硬件加速
├─ PredictionContract.sol       # 预测结果存证合约
├─ k8s_deployment.yaml          # Kubernetes 部署配置
└─ benchmark.py                 # 性能基准测试
```


## 常见问题（FAQ）
1. **Q：运行 main.py 提示缺少 tensorflow？**
   A：按上方依赖列表执行 `pip install tensorflow` 后重试。

2. **Q：预测需要什么格式的数据？**
   A：CSV 数据需包含 `voltage`、`current`、`temperature`、`acoustic` 特征列与 `remaining_life` 目标列。

3. **Q：如何查看预测结果的可信度？**
   A：`uncertainty_visualizer.py` 可输出预测置信区间，`explainer.py` 可查看注意力权重解释。

4. **Q：如何接入真实设备数据？**
   A：可参考 `data_collector.py`、`plc_interface.py`、`iot_integration.js` 中的适配接口进行扩展。


## 许可证
本项目采用 **MIT 许可证** 开源，允许商用、修改、分发及二次开发。
