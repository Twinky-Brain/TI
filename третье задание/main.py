from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import uvicorn
from snmp_core import snmp_get_raw, snmp_walk_raw


app = FastAPI(title="Raw UDP SNMP Manager")
templates = Jinja2Templates(directory="templates")

class SNMPRequest(BaseModel):
    ip: str
    port: int = 161
    community: str = "public"
    oid: str


@app.post("/api/snmp/walk")
def perform_snmp_walk(req: SNMPRequest):
    try:
        data = snmp_walk_raw(req.ip, req.port, req.community, req.oid)
        return {"status": "success", "data": data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/snmp")
def perform_snmp_request(req: SNMPRequest):
    try:
        data = snmp_get_raw(req.ip, req.port, req.community, req.oid)
        return {"status": "success", "data": data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)