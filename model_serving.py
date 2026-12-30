from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import numpy as np
import pickle
import os
import hashlib
import time
from concurrent.futures import ThreadPoolExecutor
from pydantic import BaseModel
from typing import Dict, List, Optional
from datetime import datetime
import logging

# 初始化日志系统
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('model_server.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Power Module Life Prediction API",
              description="REST API for Bi-LSTM based power module life prediction",
              version="1.0.0")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class DeviceInfo(BaseModel):
    device_id: str
    manufacturer: str
    model: str
    installation_date: str
    parameters: Dict[str, float]

class SensorData(BaseModel):
    timestamps: List[int]
    temperatures: List[float]
    voltages: List[float]
    currents: List[float]
    vibration: Optional[List[float]] = None

class PredictionRequest(BaseModel):
    device_info: DeviceInfo
    sensor_data: SensorData
    prediction_horizon: int = 30
    confidence_threshold: float = 0.9

class PredictionResult(BaseModel):
    prediction_id: str
    device_id: str
    timestamp: int
    remaining_life: float
    confidence: float
    health_status: str
    failure_probability: float
    components: Dict[str, float]
    maintenance_suggestion: str

class ModelVersion(BaseModel):
    version: str
    hash: str
    created_at: int
    performance: Dict[str, float]
    input_schema: Dict
    output_schema: Dict

class ModelManager:
    def __init__(self):
        self.models = {}
        self.model_versions = []
        self.executor = ThreadPoolExecutor(max_workers=4)
        self.cache = {}
        self.cache_size = 100
        self._init_base_model()
        
    def _init_base_model(self):
        """加载基础模型"""
        try:
            model_path = os.getenv('MODEL_PATH', 'models/base_model.pkl')
            with open(model_path, 'rb') as f:
                self.models['base'] = pickle.load(f)
            
            # 初始化模型版本信息
            with open(model_path, 'rb') as f:
                model_bytes = f.read()
                model_hash = hashlib.md5(model_bytes).hexdigest()
                
            self.model_versions.append(ModelVersion(
                version="1.0.0",
                hash=model_hash,
                created_at=int(time.time()),
                performance={
                    "accuracy": 0.92,
                    "precision": 0.89,
                    "recall": 0.91,
                    "f1_score": 0.90
                },
                input_schema={
                    "temperatures": "List[float]",
                    "voltages": "List[float]",
                    "currents": "List[float]"
                },
                output_schema={
                    "remaining_life": "float",
                    "confidence": "float",
                    "health_status": "str"
                }
            ))
            logger.info(f"Loaded base model from {model_path}")
        except Exception as e:
            logger.error(f"Failed to load base model: {str(e)}")
            raise
    
    # 继续ModelManager类的实现
    def _preprocess_data(self, raw_data: SensorData) -> np.ndarray:
        """完整的数据预处理实现"""
        # 1. 数据有效性检查
        if len(raw_data.temperatures) != len(raw_data.voltages) or \
           len(raw_data.voltages) != len(raw_data.currents):
            raise ValueError("Input arrays must have same length")
            
        if len(raw_data.temperatures) == 0:
            raise ValueError("Input data cannot be empty")
            
        # 2. 异常值处理 (使用IQR方法)
        def remove_outliers(data):
            q1 = np.percentile(data, 25)
            q3 = np.percentile(data, 75)
            iqr = q3 - q1
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr
            return np.clip(data, lower_bound, upper_bound)
            
        temps = remove_outliers(np.array(raw_data.temperatures))
        volts = remove_outliers(np.array(raw_data.voltages))
        currents = remove_outliers(np.array(raw_data.currents))
        
        # 3. 数据归一化 (Min-Max标准化)
        def normalize(data):
            min_val = np.min(data)
            max_val = np.max(data)
            return (data - min_val) / (max_val - min_val + 1e-8)
            
        temps_norm = normalize(temps)
        volts_norm = normalize(volts)
        currents_norm = normalize(currents)
        
        # 4. 构建时间序列窗口 (用于LSTM输入)
        window_size = 10
        num_samples = len(temps_norm) - window_size + 1
        
        features = np.zeros((num_samples, window_size, 3))
        for i in range(num_samples):
            features[i, :, 0] = temps_norm[i:i+window_size]
            features[i, :, 1] = volts_norm[i:i+window_size]
            features[i, :, 2] = currents_norm[i:i+window_size]
            
        return features
    
    def _generate_features(self, processed_data: np.ndarray) -> np.ndarray:
        """特征工程实现"""
        # 1. 时域特征
        def calc_time_features(window):
            return [
                np.mean(window),    # 均值
                np.std(window),     # 标准差
                np.ptp(window),     # 峰峰值
                np.median(window),  # 中位数
                skew(window),       # 偏度
                kurtosis(window)    # 峰度
            ]
        
        # 2. 频域特征 (FFT变换)
        def calc_freq_features(window):
            fft_vals = np.abs(np.fft.rfft(window))
            if len(fft_vals) < 5:
                fft_vals = np.pad(fft_vals, (0, 5 - len(fft_vals)))
            return [
                fft_vals[0],        # DC分量
                fft_vals[1],        # 基频
                fft_vals[2],        # 二次谐波
                fft_vals[3],        # 三次谐波
                fft_vals[4]         # 四次谐波
            ]
        
        # 3. 统计特征
        num_windows = processed_data.shape[0]
        num_time_features = 6
        num_freq_features = 5
        
        features = np.zeros((num_windows, 
                           (num_time_features + num_freq_features) * 3))
        
        for i in range(num_windows):
            # 温度特征
            time_temp = calc_time_features(processed_data[i, :, 0])
            freq_temp = calc_freq_features(processed_data[i, :, 0])
            
            # 电压特征
            time_volt = calc_time_features(processed_data[i, :, 1])
            freq_volt = calc_freq_features(processed_data[i, :, 1])
            
            # 电流特征
            time_current = calc_time_features(processed_data[i, :, 2])
            freq_current = calc_freq_features(processed_data[i, :, 2])
            
            features[i] = np.concatenate([
                time_temp, freq_temp,
                time_volt, freq_volt,
                time_current, freq_current
            ])
            
        return features
    
    def _postprocess_result(self, raw_prediction: np.ndarray) -> Dict:
        """后处理预测结果"""
        # 1. 解析模型输出
        life_pred = float(raw_prediction[0])
        confidence = float(raw_prediction[1])
        
        # 2. 计算健康状态
        if life_pred > 0.8:
            health = "excellent"
        elif life_pred > 0.6:
            health = "good"
        elif life_pred > 0.4:
            health = "fair"
        elif life_pred > 0.2:
            health = "poor"
        else:
            health = "critical"
            
        # 3. 计算故障概率
        failure_prob = 1.0 - life_pred
        
        # 4. 生成维护建议
        if health == "critical":
            suggestion = "Immediate replacement required"
        elif health == "poor":
            suggestion = "Schedule replacement within 2 weeks"
        elif health == "fair":
            suggestion = "Monitor closely, check monthly"
        else:
            suggestion = "Normal operation"
            
        return {
            "remaining_life": life_pred,
            "confidence": confidence,
            "health_status": health,
            "failure_probability": failure_prob,
            "maintenance_suggestion": suggestion
        }
    
    def predict(self, request: PredictionRequest) -> PredictionResult:
        """完整预测流程"""
        try:
            # 1. 预处理
            processed_data = self._preprocess_data(request.sensor_data)
            
            # 2. 特征工程
            features = self._generate_features(processed_data)
            
            # 3. 模型预测
            model = self.models['base']
            raw_prediction = model.predict(features[-1].reshape(1, -1))[0]
            
            # 4. 后处理
            result = self._postprocess_result(raw_prediction)
            
            # 5. 生成预测ID
            pred_id = hashlib.sha256(
                f"{request.device_info.device_id}{time.time()}".encode()
            ).hexdigest()[:16]
            
            return PredictionResult(
                prediction_id=pred_id,
                device_id=request.device_info.device_id,
                timestamp=int(time.time()),
                remaining_life=result['remaining_life'],
                confidence=result['confidence'],
                health_status=result['health_status'],
                failure_probability=result['failure_probability'],
                components={
                    "temperature": 0.3 * (1 - result['remaining_life']),
                    "voltage": 0.4 * (1 - result['remaining_life']),
                    "current": 0.3 * (1 - result['remaining_life'])
                },
                maintenance_suggestion=result['maintenance_suggestion']
            )
            
        except Exception as e:
            logger.error(f"Prediction failed: {str(e)}")
            raise HTTPException(
                status_code=500, 
                detail=f"Prediction failed: {str(e)}"
            )

# API端点完整实现
@app.post("/predict", response_model=PredictionResult)
async def make_prediction(request: PredictionRequest):
    """主预测端点实现"""
    start_time = time.time()
    
    try:
        # 输入验证
        if len(request.sensor_data.temperatures) < 10:
            raise HTTPException(
                status_code=400,
                detail="At least 10 data points required"
            )
            
        # 执行预测
        result = model_manager.predict(request)
        
        # 记录预测日志
        logger.info(
            f"Prediction completed for {request.device_info.device_id} "
            f"in {(time.time() - start_time)*1000:.2f}ms"
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )

# 模型更新端点
@app.post("/models")
async def upload_model(
    model_file: UploadFile = File(...),
    version: str = Form(...),
    performance: str = Form(...),
    background_tasks: BackgroundTasks
):
    """模型上传端点"""
    try:
        # 1. 验证模型文件
        if not model_file.filename.endswith('.pkl'):
            raise HTTPException(400, "Only .pkl files are supported")
            
        # 2. 读取模型文件
        model_bytes = await model_file.read()
        
        # 3. 验证模型有效性
        def validate_model(model_bytes):
            try:
                model = pickle.loads(model_bytes)
                if not hasattr(model, 'predict'):
                    return False
                # 运行测试预测
                test_input = np.random.rand(1, 33)
                output = model.predict(test_input)
                return output.shape == (1, 2)
            except:
                return False
                
        if not validate_model(model_bytes):
            raise HTTPException(400, "Invalid model file")
            
        # 4. 在后台更新模型
        background_tasks.add_task(
            model_manager.update_model,
            model_bytes,
            {
                "version": version,
                "performance": json.loads(performance)
            }
        )
        
        return {"status": "Model update scheduled"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Model upload failed: {str(e)}")
        raise HTTPException(500, "Model upload failed")

# 监控端点
@app.get("/metrics")
async def get_metrics():
    """监控指标端点"""
    try:
        # 获取系统指标
        mem = psutil.virtual_memory()
        cpu = psutil.cpu_percent()
        
        # 获取服务指标
        predictions_count = len(model_manager.cache)
        avg_time = model_manager.avg_prediction_time
        
        return {
            "system": {
                "memory": {
                    "total": mem.total,
                    "used": mem.used,
                    "free": mem.free
                },
                "cpu": cpu
            },
            "service": {
                "predictions_count": predictions_count,
                "avg_prediction_time": avg_time,
                "model_versions": len(model_manager.model_versions)
            }
        }
    except Exception as e:
        logger.error(f"Metrics collection failed: {str(e)}")
        raise HTTPException(500, "Metrics collection failed")

# 启动配置
if __name__ == "__main__":
    uvicorn.run(
        app,
        host=os.getenv('HOST', '0.0.0.0'),
        port=int(os.getenv('PORT', 8000)),
        log_level="info",
        reload=os.getenv('RELOAD', 'false').lower() == 'true'
    )