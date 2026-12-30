#include <vector>

class PredictionEngine {
public:
    PredictionEngine(const std::string& model_path);
    
    std::vector<float> predict(const std::vector<std::vector<float>>& features);
    
private:
    void loadModel(const std::string& model_path);
};