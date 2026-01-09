from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.services.llm_agent.app.api import router

app = FastAPI(title="Generative Health Agent", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)