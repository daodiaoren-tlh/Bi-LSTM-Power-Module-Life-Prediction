from sklearn.ensemble import IsolationForest
from statsmodels.tsa.seasonal import seasonal_decompose

class DataQualityChecker:
    @staticmethod
    def check_quality(data):
        """检查数据质量"""
        issues = []
        
        # 检查缺失值
        if data.isnull().any().any():
            issues.append('存在缺失值')
            
        # 检查异常值
        if (data['current'] > 20).any():
            issues.append('电流值异常高')
            
        # 检查数据范围
        if (data['temperature'] < -40).any() or (data['temperature'] > 150).any():
            issues.append('温度值超出合理范围')
            
        return issues if issues else '数据质量良好'
    
    @staticmethod
    def check_statistical_metrics(data):
        """检查统计指标是否在合理范围内"""
        issues = []
        
        # 电压统计检查
        voltage_stats = data['voltage'].describe()
        if voltage_stats['std'] > 50:
            issues.append('电压波动过大(标准差>50)')
            
        # 温度变化率检查
        temp_diff = data['temperature'].diff().abs()
        if (temp_diff > 10).any():
            issues.append('温度变化率异常(单次变化>10℃)')
            
        return issues
    
    @staticmethod
    def check_temporal_continuity(data, time_col='timestamp', max_gap=60):
        """检查数据时间连续性"""
        data[time_col] = pd.to_datetime(data[time_col])
        time_diff = data[time_col].diff().dt.total_seconds()
        
        gaps = time_diff[time_diff > max_gap]
        if not gaps.empty:
            return f"发现数据缺口: {len(gaps)}处, 最大间隔{gaps.max()}秒"
        return "时间连续性良好"
    
    @staticmethod
    def check_sensor_consistency(data):
        """检查多传感器数据一致性"""
        issues = []
        
        # 电流-温度关系检查
        high_current = data['current'] > 15
        low_temp = data['temperature'] < 40
        if (high_current & low_temp).any():
            issues.append('高电流时温度异常低')
            
        # 电压-电流关系检查
        low_voltage = data['voltage'] < 380
        low_current = data['current'] < 5
        if (low_voltage & low_current).any():
            issues.append('低电压时电流异常低')
            
        return issues
    
    from scipy.stats import ks_2samp
    
    @staticmethod
    def detect_data_drift(current_data, reference_data):
            """检测数据分布漂移"""
            drift_results = {}
            
            for col in ['voltage', 'current', 'temperature']:
                stat, p_value = ks_2samp(
                    reference_data[col].dropna(),
                    current_data[col].dropna()
                )
                drift_results[col] = {
                    'p_value': p_value,
                    'drift_detected': p_value < 0.05
                }
                
            return drift_results
    
    @staticmethod
    def auto_repair(data):
        """尝试自动修复常见数据问题"""
        repaired = data.copy()
        
        # 修复明显异常值
        repaired['current'] = repaired['current'].clip(0, 20)
        repaired['temperature'] = repaired['temperature'].clip(-40, 150)
        
        # 线性插补缺失值
        repaired = repaired.interpolate()
        
        return repaired
    
    @staticmethod
    def detect_abnormal_patterns(data, n_estimators=100):
        """使用孤立森林检测异常模式"""
        model = IsolationForest(n_estimators=n_estimators)
        features = data[['voltage', 'current', 'temperature']]
        preds = model.fit_predict(features)
        
        anomalies = data[preds == -1]
        if not anomalies.empty:
            return f"检测到{len(anomalies)}条异常模式数据"
        return "未检测到异常模式"
    
    @staticmethod
    def check_seasonality(data, time_col='timestamp', value_col='current', period=24):
        """检查数据周期性特征"""
        ts_data = data.set_index(time_col)[value_col]
        try:
            decomposition = seasonal_decompose(ts_data, period=period)
            seasonal_strength = decomposition.seasonal.std() / ts_data.std()
            
            if seasonal_strength < 0.1:
                return "周期性特征较弱"
            return f"检测到明显周期性(强度: {seasonal_strength:.2f})"
        except:
            return "周期性分析失败"
    
    @staticmethod
    def check_cross_device_consistency(devices_data):
        """检查多设备间数据一致性"""
        issues = []
        
        # 检查同型号设备温度差异
        for model, group in devices_data.groupby('model'):
            temp_diff = group['temperature'].max() - group['temperature'].min()
            if temp_diff > 15:
                issues.append(f"型号{model}设备间温度差异过大({temp_diff:.1f}℃)")
                
        # 检查电压分布一致性
        voltage_std = devices_data.groupby('location')['voltage'].std()
        if voltage_std.max() > 10:
            issues.append("不同位置电压波动差异显著")
            
        return issues if issues else "多设备间数据一致性良好"
    
    @staticmethod
    def check_data_freshness(data, time_col='timestamp', threshold_min=5):
        """检查数据时效性"""
        latest_time = pd.to_datetime(data[time_col]).max()
        time_diff = (pd.Timestamp.now() - latest_time).total_seconds() / 60
        
        if time_diff > threshold_min:
            return f"数据已过期{time_diff:.1f}分钟"
        return "数据时效性良好"
    
    class QualityAlertSystem:
        def __init__(self, config_path='alert_config.json'):
            with open(config_path) as f:
                self.config = json.load(f)
            
        def check_and_alert(self, data):
            """检查数据质量并触发报警"""
            alerts = []
            
            # 检查各项指标
            for check in self.config['checks']:
                result = getattr(DataQualityChecker, check['method'])(data)
                if isinstance(result, str) and '异常' in result:
                    alerts.append({
                        'type': check['name'],
                        'message': result,
                        'severity': check['severity']
                    })
                elif isinstance(result, list):
                    alerts.extend({
                        'type': check['name'],
                        'message': msg,
                        'severity': check['severity']
                    } for msg in result)
            
            # 触发报警
            if alerts:
                self._trigger_alerts(alerts)
            
            return alerts
        
        def _trigger_alerts(self, alerts):
            """实际触发报警"""
            # 实现邮件、短信等报警方式
            pass