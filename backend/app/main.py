from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import doc, sql, print_debug, schedule
from app.skills import doc_converter, sql_generator, print_debug as print_debug_skill  # noqa: F401  register skills

app = FastAPI(title="TeamTools API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(doc.router, prefix="/api/v1/doc", tags=["文档转换"])
app.include_router(sql.router, prefix="/api/v1/sql", tags=["SQL生成"])
app.include_router(print_debug.router, prefix="/api/v1/print", tags=["票版调试"])
app.include_router(schedule.router, prefix="/api/v1/schedule", tags=["排期检查"])

@app.get("/")
async def root():
    return {"message": "TeamTools API", "version": "1.0.0"}

@app.get("/health")
async def health():
    return {"status": "healthy"}