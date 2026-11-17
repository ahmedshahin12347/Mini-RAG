from enum import Enum 

class VectordbProvidersEnum(Enum):
    QDRANT = "qdrant"

class DistanceMetricEnum(Enum):
    COSINE = "cosine"
    DOT_PRODUCT = "dot_product"
    EUCLID = "euclid"