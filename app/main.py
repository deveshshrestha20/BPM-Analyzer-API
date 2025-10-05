from app.api import youtube,task
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

# Initialize the FastAPI app
app = FastAPI(
    title="Guitar BPM Analyzer API",
    description="An API to analyze the BPM of fingerstyle guitar videos from YouTube.",
    version="1.0.0"
)

app.include_router(
    youtube.router,
    prefix="",
    tags=["YouTube Video to WAV Converter"]
)
app.include_router(
    task.router,
    prefix="",
    tags=["Task BPM Calculator"]
)

origins = [
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}