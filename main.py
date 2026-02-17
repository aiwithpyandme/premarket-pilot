from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import yfinance as yf

app = FastAPI()
templates = Jinja2Templates(directory="templates")


# -------------------------------
# Fetch Previous Day High / Low
# -------------------------------
def get_previous_day_levels(ticker: str):
    try:
        stock = yf.Ticker(ticker)
        data = stock.history(period="5d")

        if data.empty or len(data) < 2:
            return None, None

        previous_day = data.iloc[-2]

        pdh = float(previous_day["High"])
        pdl = float(previous_day["Low"])

        return round(pdh, 2), round(pdl, 2)

    except Exception as e:
        print("Error fetching data:", e)
        return None, None



# -------------------------------
# Home Page
# -------------------------------
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {
        "request": request
    })


# -------------------------------
# Analyze Route
# -------------------------------
@app.post("/analyze", response_class=HTMLResponse)
async def analyze(
    request: Request,
    ticker: str = Form(...),
    premarket_high: float = Form(...),
    premarket_low: float = Form(...)
):

    ticker = ticker.upper()
    pdh, pdl = get_previous_day_levels(ticker)

    if pdh is None or pdl is None:
        return templates.TemplateResponse("index.html", {
            "request": request,
            "error": "Could not fetch market data. Try again."
        })

    # Determine Bias
    if premarket_high > pdh:
        bias = "Bullish Breakout"
    elif premarket_low < pdl:
        bias = "Bearish Breakdown"
    else:
        bias = "Range Day"

    return templates.TemplateResponse("index.html", {
        "request": request,
        "ticker": ticker,
        "pdh": pdh,
        "pdl": pdl,
        "premarket_high": premarket_high,
        "premarket_low": premarket_low,
        "bias": bias
    })
