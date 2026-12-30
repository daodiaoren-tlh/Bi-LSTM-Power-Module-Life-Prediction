import seaborn as sns
import matplotlib.pyplot as plt

class FeatureImportanceVisualizer:
    def plot_heatmap(self, importance_matrix):
        plt.figure(figsize=(12, 8))
        sns.heatmap(importance_matrix, annot=True, cmap='YlOrRd')
        plt.title('特征重要性热力图')
        plt.show()