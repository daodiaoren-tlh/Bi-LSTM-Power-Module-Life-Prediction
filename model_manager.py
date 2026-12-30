import os
import shutil
from datetime import datetime

class ModelVersionManager:
    def __init__(self, model_dir='models'):
        self.model_dir = model_dir
        os.makedirs(model_dir, exist_ok=True)
    
    def save_version(self, model, version_notes=''):
        """保存模型新版本"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        version_path = os.path.join(self.model_dir, f'version_{timestamp}')
        
        # 保存模型
        model.save(os.path.join(version_path, 'model.h5'))
        
        # 保存元数据
        with open(os.path.join(version_path, 'metadata.txt'), 'w') as f:
            f.write(f'Version: {timestamp}\nNotes: {version_notes}')
        
        return version_path
    
    def load_version(self, version_id):
        """加载特定版本模型"""
        version_path = os.path.join(self.model_dir, f'version_{version_id}')
        return load_model(os.path.join(version_path, 'model.h5'))