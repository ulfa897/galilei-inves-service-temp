from loguru import logger
from typing import Annotated
from fastapi import APIRouter, Body, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from configs import app_config

from .app import Sentiment

fast_api_config = app_config.fast_api

security = HTTPBearer()
def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    if token != fast_api_config.secret_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing token"
        )
    return True


router = APIRouter(prefix='/v1/sentiment', tags=['/v1/sentiment'])

@router.post("/sentiment_analysis")
@logger.catch(reraise=True)
def get_sentiment(
    topic: Annotated[str, Body()],
    website: Annotated[str, Body()],
    # authorized: bool = Depends(verify_token)
):
    result = Sentiment.sentiment_analysis(website, topic)
    data = Sentiment.extract_sentiment(result['result'])
    return JSONResponse(
        data
    )

@router.post("/asentiment_analysis")
@logger.catch(reraise=True)
async def aget_sentiment(
    topic: Annotated[str, Body()],
    website: Annotated[str, Body()],
    # authorized: bool = Depends(verify_token)
):
    result  = await Sentiment.asentiment_analysis(website, topic)
    data = Sentiment.extract_sentiment(result['result'])
    return JSONResponse(
        data
    )

@router.post("/claude_agent")
@logger.catch(reraise=True)
def claude_agent(
    question: Annotated[str, Body(embed=True)]
    # authorized: bool = Depends(verify_token)
):
    result = Sentiment.claude_agent(question)
    data = Sentiment.extract_sentiment(result['result'])
    return JSONResponse(
        data
    )