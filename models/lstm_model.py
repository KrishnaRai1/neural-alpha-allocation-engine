"""PyTorch LSTM used by the reproducible research pipeline."""
from research.engine import SequenceNet

def build_lstm_model(input_shape):
    return SequenceNet(input_shape[-1], 'LSTM')
