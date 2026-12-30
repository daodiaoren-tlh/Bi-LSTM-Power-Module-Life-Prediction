import plotly.graph_objects as go

class Interactive3DVisualizer:
    def plot_3d_lifespan(self, predictions, features):
        fig = go.Figure(data=[go.Scatter3d(
            x=features[:,0],
            y=features[:,1],
            z=predictions,
            mode='markers',
            marker=dict(size=5, color=predictions, colorscale='Viridis')
        )])
        fig.update_layout(scene=dict(
            xaxis_title='温度',
            yaxis_title='电流',
            zaxis_title='预测寿命'))
        fig.show()