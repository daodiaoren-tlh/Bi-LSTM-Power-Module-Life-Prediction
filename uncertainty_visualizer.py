import seaborn as sns

class UncertaintyVisualizer:
    def __init__(self):
        self.palette = sns.color_palette()
    
    def plot_uncertainty(self, predictions, std_devs):
        sns.scatterplot(x=predictions, y=std_devs, palette=self.palette)