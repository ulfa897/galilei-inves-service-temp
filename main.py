from app import app
from mangum import Mangum

@app.get("/")
def index():
    return "Hello World!"


lambda_handler = Mangum(app)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",  # module:variable
        host="127.0.0.1",
        port=8000,
        reload=True  # reload only when developing
    )