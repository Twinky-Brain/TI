import math
from typing import List, Dict

def calculate_entropies(matrix: List[List[float]]) -> Dict[str, float]:
    h_xy = 0.0
    p_x = [sum(row) for row in matrix]
    p_y = [sum(col) for col in zip(*matrix)]

    for row in matrix:
        for p in row:
            if p > 0:
                h_xy -= p * math.log2(p)

    h_x = sum(-p * math.log2(p) for p in p_x if p > 0)
    h_y = sum(-p * math.log2(p) for p in p_y if p > 0)

    h_y_given_x = h_xy - h_x
    h_x_given_y = h_xy - h_y

    return {
        "H_XY": round(h_xy, 4),
        "H_X": round(h_x, 4),
        "H_Y": round(h_y, 4),
        "H_Y_given_X": round(h_y_given_x, 4),
        "H_X_given_Y": round(h_x_given_y, 4)
    }