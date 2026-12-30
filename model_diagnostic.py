from datetime import datetime

class ModelDiagnostic:
    def generate_report(self, model):
        return {
            "timestamp": datetime.now(),
            "model_summary": str(model.summary())
        }