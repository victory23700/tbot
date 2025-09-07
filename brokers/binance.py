import ccxt

class BinanceBroker:
    def __init__(self, api_key="", api_secret=""):
        self.exchange = ccxt.binance({
            "apiKey": api_key,
            "secret": api_secret,
            "enableRateLimit": True
        })

    def get_price(self, symbol="BTC/USDT"):
        ticker = self.exchange.fetch_ticker(symbol)
        return ticker["last"]

    def place_order(self, side, amount, symbol="BTC/USDT"):
        return self.exchange.create_market_order(symbol, side, amount)

    def get_balance(self):
        return self.exchange.fetch_balance()
