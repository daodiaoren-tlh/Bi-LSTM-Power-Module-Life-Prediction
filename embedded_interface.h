#ifdef __cplusplus
extern "C" {
#endif

typedef struct {
    float voltage;
    float current;
    float temperature;
} PowerModuleData;

float predict_life(PowerModuleData data);

#ifdef __cplusplus
}
#endif