from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Routers — uncomment as each phase is built
# from app.api import simulations, classifier, heatmap, redteam, reports

app = FastAPI(title="AgentSim API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# app.include_router(simulations.router, prefix="/api", tags=["simulations"])
# app.include_router(classifier.router, prefix="/api", tags=["classifier"])
# app.include_router(heatmap.router, prefix="/api", tags=["heatmap"])
# app.include_router(redteam.router, prefix="/api", tags=["redteam"])
# app.include_router(reports.router, prefix="/api", tags=["reports"])

@app.get("/health")
async def health():
    return {"status": "ok"}
