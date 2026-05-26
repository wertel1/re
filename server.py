
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware
import requests

app = FastAPI(title="Currency Converter API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

API_KEY = "1c54de39a0b592514bf98baf"
API_URL = f"https://v6.exchangerate-api.com/v6/{API_KEY}/latest/USD"

SUPPORTED_CURRENCIES = ["USD", "EUR", "RUB", "GBP", "JPY", "CNY"]

FALLBACK_RATES = {
    "USD": 1.0, "EUR": 0.85, "RUB": 75.0,
    "GBP": 0.73, "JPY": 110.0, "CNY": 6.45
}


class ConvertRequest(BaseModel):
    amount: float = Field(..., ge=0, description="Сумма (не отрицательная)")
    from_currency: str
    to_currency: str


class ConvertResponse(BaseModel):
    success: bool
    amount: float
    from_currency: str
    to_currency: str
    result: float
    rate: float


def get_exchange_rates():
    """
    Получает актуальные курсы с вашего API.
    При ошибке возвращает фиксированные курсы.
    """
    try:
        response = requests.get(API_URL, timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data.get("result") == "success":
                rates = data.get("conversion_rates", {})
           
                return {
                    curr: rates.get(curr, FALLBACK_RATES.get(curr, 1.0))
                    for curr in SUPPORTED_CURRENCIES
                }
    except Exception as e:
        print(f"⚠️ API ошибка: {e}") 
    return FALLBACK_RATES.copy()


@app.get("/currencies")
def get_currencies():
    """Список поддерживаемых валют"""
    return {"currencies": SUPPORTED_CURRENCIES}


@app.post("/convert", response_model=ConvertResponse)
def convert_currency(req: ConvertRequest):
    """Конвертация валют"""
    
    from_curr = req.from_currency.upper()
    to_curr = req.to_currency.upper()

    if from_curr not in SUPPORTED_CURRENCIES:
        raise HTTPException(
            status_code=400,
            detail=f"❌ Неизвестная валюта: {from_curr}. "
                   f"Допустимые: {', '.join(SUPPORTED_CURRENCIES)}"
        )
    
    if to_curr not in SUPPORTED_CURRENCIES:
        raise HTTPException(
            status_code=400,
            detail=f"❌ Неизвестная валюта: {to_curr}. "
                   f"Допустимые: {', '.join(SUPPORTED_CURRENCIES)}"
        )
    

    rates = get_exchange_rates()
    

    amount_in_usd = req.amount / rates[from_curr]
    result = amount_in_usd * rates[to_curr]
    rate = rates[to_curr] / rates[from_curr]
    
    return ConvertResponse(
        success=True,
        amount=req.amount,
        from_currency=from_curr,
        to_currency=to_curr,
        result=round(result, 2),
        rate=round(rate, 4)
    )


if __name__ == "__main__":
    import uvicorn
    print("🚀 Сервер запущен: http://127.0.0.1:8000")
    print(f"🔗 API ключ: {API_KEY[:10]}...")
    uvicorn.run(app, host="127.0.0.1", port=8000)