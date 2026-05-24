import math
from fastapi import APIRouter, HTTPException
from models import MatrixInput
from calculations import calculate_entropies

router = APIRouter()

@router.post("/calculate")
def calculate(data: MatrixInput):
    total_prob = sum(sum(row) for row in data.matrix)
    if not math.isclose(total_prob, 1.0, rel_tol=1e-5):
        raise HTTPException(status_code=400, detail="Сумма совместных вероятностей должна быть равна 1")
    
    return calculate_entropies(data.matrix)