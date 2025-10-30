import torch, torch.nn as nn

class LSTMForecaster(nn.Module):
    def __init__(self, in_dim: int, hidden: int=64, layers: int=2, dropout: float=0.1, out_horizon: int=24):
        super().__init__()
        self.lstm = nn.LSTM(input_size=in_dim, hidden_size=hidden, num_layers=layers, dropout=dropout, batch_first=True)
        self.head = nn.Linear(hidden, out_horizon)  # multi-horizon regression
    def forward(self, x):
        y,_ = self.lstm(x)
        out = self.head(y[:, -1, :])
        return out
