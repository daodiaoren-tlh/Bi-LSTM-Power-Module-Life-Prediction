import schedule
import time

class AutoRetrain:
    def __init__(self, data_monitor_path, retrain_interval=24):
        self.data_path = data_monitor_path
        self.interval = retrain_interval  # 小时
    
    def start(self):
        """启动定时再训练任务"""
        schedule.every(self.interval).hours.do(self._retrain_job)
        
        while True:
            schedule.run_pending()
            time.sleep(1)
    
    def _retrain_job(self):
        """再训练任务"""
        # 检查新数据
        new_data = self._check_new_data()
        if new_data:
            # 加载现有模型
            model = load_model('current_model.h5')
            
            # 使用新数据训练
            X_new, y_new = processor.preprocess_data(new_data)
            model.fit(X_new, y_new, epochs=10, verbose=0)
            
            # 保存新版本
            version_mgr.save_version(model, '自动再训练')
            
            # 更新当前模型
            model.save('current_model.h5')