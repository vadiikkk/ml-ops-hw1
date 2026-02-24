from .base_model import BaseModel
from .linear_model import LinearModel
from .tree_model import TreeModel

MODEL_REGISTRY = {
    'linear': LinearModel,
    'tree': TreeModel
}
