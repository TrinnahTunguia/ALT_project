import multiprocessing

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from altproject.pipeline import Pipeline

app = FastAPI(title="Baybayin Transliteration API")
pipeline = Pipeline()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request models
class TransliterationRequest(BaseModel):
    text: str


class BaybayinRequest(BaseModel):
    text: str
    top_k: int = 5


# Health check
@app.get("/health")
def health_check():
    return {"status": "API is running"}


# Filipino to Baybayin
@app.post("/api/filipino-to-baybayin")
def filipino_to_baybayin(request: TransliterationRequest):
    result = pipeline.from_filipino(request.text)

    return {
        "input": request.text,
        "result": result
    }


# Baybayin to Filipino
@app.post("/api/baybayin-to-filipino")
def baybayin_to_filipino(request: BaybayinRequest):
    result = pipeline.from_baybayin(
        request.text,
        request.top_k
    )

    return {
        "input": request.text,
        "candidates": [list(candidate) for candidate in result]
    }

def main():
    multiprocessing.freeze_support()
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=False, workers=1)

if __name__ == "__main__":
    main()
