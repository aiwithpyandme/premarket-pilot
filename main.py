from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
import yfinance as yf

app = FastAPI()
templates = Jinja2Templates(directory="templates")


def get_previous_day_levels(ticker):
    data = yf.download(ticker, period="2d", interval="1d")
    previous_day = data.iloc[-2]
    return round(previous_day["High"], 2), round(previous_day["Low"], 2)


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/analyze", response_class=HTMLResponse)
async def analyze(request: Request, ticker: str = Form(...),
                  premarket_high: float = Form(...),
                  premarket_low: float = Form(...)):

    pdh, pdl = get_previous_day_levels(ticker.upper())

    bias = "Range"
    if premarket_high > pdh:
        bias = "Bullish Breakout"
    elif premarket_low < pdl:
        bias = "Bearish Breakdown"

    return templates.TemplateResponse("index.html", {
        "request": request,
        "ticker": ticker.upper(),
        "pdh": pdh,
        "pdl": pdl,
        "premarket_high": premarket_high,
        "premarket_low": premarket_low,
        "bias": bias
    })
