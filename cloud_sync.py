import boto3

class CloudSync:
    def __init__(self, bucket_name):
        self.s3 = boto3.client('s3')
        self.bucket = bucket_name
    
    def upload_model(self, model_path):
        # ... existing code ...
        self.s3.upload_file(model_path, self.bucket, 'models/latest.h5')