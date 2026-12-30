from flask import Flask, request, jsonify
from flask_jwt_extended import JWTManager, jwt_required, create_access_token
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flasgger import Swagger

app = Flask(__name__)
app.config['JWT_SECRET_KEY'] = 'your-secret-key'
jwt = JWTManager(app)

@app.route('/login', methods=['POST'])
def login():
    """用户登录获取token"""
    username = request.json.get('username')
    password = request.json.get('password')
    
    # 验证用户(简化示例)
    if username == 'admin' and password == 'admin123':
        access_token = create_access_token(identity=username)
        return jsonify(access_token=access_token)
    
    return jsonify({"msg": "Bad username or password"}), 401

@app.route('/protected', methods=['GET'])
@jwt_required()
def protected():
    """需要认证的端点"""
    return jsonify({"msg": "访问成功"})

app.config['SWAGGER'] = {
    'title': '功率模块寿命预测API',
    'version': '1.0',
    'description': '基于Bi-LSTM的功率模块寿命预测系统API文档'
}
swagger = Swagger(app)

@app.route('/predict', methods=['POST'])
def predict():
    """
    功率模块寿命预测接口
    ---
    parameters:
      - name: body
        in: body
        required: true
        schema:
          id: input_data
          properties:
            voltage:
              type: number
              description: 电压值
            current:
              type: number
              description: 电流值
    responses:
      200:
        description: 预测结果
    """
    data = request.json
    
    # 预处理数据
    processor = DataProcessor()
    X = processor.process_input(data)
    
    # 加载模型并预测
    predictor = LifePredictor()
    result = predictor.predict(X)
    
    return jsonify({
        'rul': result[0],
        'status': 'success'
    })


from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

@app.route('/predict')
@limiter.limit("10/minute")  # 每分钟最多10次请求
@jwt_required()
def predict():
    """预测API接口"""
    data = request.json
    
    # 预处理数据
    processor = DataProcessor()
    X = processor.process_input(data)
    
    # 加载模型并预测
    predictor = LifePredictor()
    result = predictor.predict(X)
    
    return jsonify({
        'rul': result[0],
        'status': 'success'
    })


@app.route('/health', methods=['GET'])
def health_check():
    """API健康检查"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.datetime.now().isoformat(),
        'version': '1.0.0'
    })


@app.route('/batch_predict', methods=['POST'])
def batch_predict():
    """批量预测接口"""
    batch_data = request.json
    
    if not isinstance(batch_data, list):
        return jsonify({"error": "需要数组格式的输入数据"}), 400
    
    results = []
    for data in batch_data:
        try:
            X = processor.process_input(data)
            result = predictor.predict(X)
            results.append({
                'input': data,
                'rul': result[0],
                'status': 'success'
            })
        except Exception as e:
            results.append({
                'input': data,
                'error': str(e),
                'status': 'failed'
            })
    
    return jsonify(results)