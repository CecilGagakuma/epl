"""HTTP API for the Premier League stats pipeline.

Run it from the project root:
    uvicorn epl.api:app --app-dir src --reload
"""

from fastapi import FastAPI

app = FastAPI(title="EPL Stats API")


@app.get("/health")
def health() -> dict[str, str]:
    """Report that the API is running."""
    return {"status": "ok"}
