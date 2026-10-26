"""Genuine multi-head attention encoder used by the research pipeline."""
from research.engine import SequenceNet

def build_transformer_model(input_shape):
    return SequenceNet(input_shape[-1], 'Transformer')
