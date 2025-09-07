from flask import Flask, request
from flask_socketio import SocketIO
import brokers
import strategies

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

current_bot = None

@app.route("/start_bot", methods=["POST"])
def start_bot():
    global current_bot
    data = request.json
    broker_name = data["broker"]
    strategy_name = data["strategy"]

    broker = brokers.load_broker(broker_name)
    strategy = strategies.load_strategy(strategy_name)

    current_bot = strategy(broker, socketio)
    current_bot.start()

    return {"status": "started", "broker": broker_name, "strategy": strategy_name}

@app.route("/stop_bot", methods=["POST"])
def stop_bot():
    global current_bot
    if current_bot:
        current_bot.stop()
        current_bot = None
    return {"status": "stopped"}

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000)
