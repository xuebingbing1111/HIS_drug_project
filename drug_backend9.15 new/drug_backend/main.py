"""HIS 药品管理系统 API 入口（阶段1重构中，路由逐步接入）"""
import logging
import os

import uvicorn
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from ApiService import alerts, applies, auth, batches, categories, drugsApi, inboundApi, planApi, purchasePlanApi, returns, stocktakes, suppliersApi, transactions, usersApi, warehousesApi
from utils import BizError, ok

app = FastAPI(title="HIS 药品管理系统 API", version="2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)

@app.exception_handler(BizError)
async def biz_error_handler(request: Request, exc: BizError):
    return JSONResponse({"code": exc.biz_code, "data": None, "message": exc.biz_message})

@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    logging.error(f"[422 VALIDATION ERROR] {request.method} {request.url.path} => {errors}")
    msgs = []
    for e in errors:
        loc = " → ".join(str(x) for x in e["loc"])
        msgs.append(f"{loc}: {e['msg']}")
    return JSONResponse(
        {"code": 422, "data": {"errors": errors}, "message": "数据验证失败: " + "; ".join(msgs)},
        status_code=422,
    )

@app.exception_handler(Exception)
async def global_error_handler(request: Request, exc: Exception):
    return JSONResponse({"code": 500, "data": None, "message": f"服务器内部错误：{exc}"}, status_code=500)

app.include_router(auth.router)
app.include_router(usersApi.router)
app.include_router(warehousesApi.router)
app.include_router(categories.router)
app.include_router(drugsApi.router)
app.include_router(suppliersApi.router)
app.include_router(batches.router)
app.include_router(transactions.router)
app.include_router(alerts.router)
app.include_router(planApi.router)
app.include_router(purchasePlanApi.router)
app.include_router(inboundApi.router)
app.include_router(returns.router)
app.include_router(applies.router)
app.include_router(stocktakes.router)

@app.get("/")
def root():
    return ok(message="HIS 药品管理系统 API 运行中")

if __name__ == "__main__":
    uvicorn.run(app, host='127.0.0.1', port=8080)