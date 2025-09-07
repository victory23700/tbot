import time
import threading
import pandas as pd

class EMAStrategy:
    def __init__(self, broker, socketio, symbol="BTC/USDT", interval=10):
        self.broker = broker
        self.socketio = socketio
        self.running = False
        self.symbol = symbol
        self.interval = interval
        self.thread = None

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self.run)
        self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join()

    def run(self):
        prices = []
        while self.running:
            price = self.broker.get_price(self.symbol)
            prices.append(price)

            if len(prices) > 50:  # keep history
                prices.pop(0)

            df = pd.DataFrame(prices, columns=["price"])
            df["ema_fast"] = df["price"].ewm(span=5).mean()
            df["ema_slow"] = df["price"].ewm(span=20).mean()

            if len(df) > 20:
                if df["ema_fast"].iloc[-2] < df["ema_slow"].iloc[-2] and df["ema_fast"].iloc[-1] > df["ema_slow"].iloc[-1]:
                    self.broker.place_order("buy", 0.001, self.symbol)
                    self.socketio.emit("trade_log", {"message": f"BUY at {price}"})
                elif df["ema_fast"].iloc[-2] > df["ema_slow"].iloc[-2] and df["ema_fast"].iloc[-1] < df["ema_slow"].iloc[-1]:
                    self.broker.place_order("sell", 0.001, self.symbol)
                    self.socketio.emit("trade_log", {"message": f"SELL at {price}"})

            self.socketio.emit("price_update", {"price": price})
            time.sleep(self.interval)
