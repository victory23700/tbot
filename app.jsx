import React, { useEffect, useState, useRef } from 'react';
import io from 'socket.io-client';
import axios from 'axios';

const socket = io('http://localhost:5000');

export default function App() {
  const [price, setPrice] = useState(null);
  const [trades, setTrades] = useState([]);
  const [running, setRunning] = useState(false);

  useEffect(() => {
    socket.on('price', (p) => {
      setPrice(p.price);
    });
    socket.on('trade', (t) => {
      setTrades(prev => [t, ...prev].slice(0, 50));
    });
    // get initial state
    axios.get('http://localhost:5000/api/state').then(r => {
      setRunning(r.data.running);
      if (r.data.last_price) setPrice(r.data.last_price.price);
    }).catch(()=>{});
    return () => {
      socket.off('price');
      socket.off('trade');
    };
  }, []);

  const start = async () => {
    await axios.post('http://localhost:5000/api/start');
    setRunning(true);
  };
  const stop = async () => {
    await axios.post('http://localhost:5000/api/stop');
    setRunning(false);
  };

  return (
    <div className="min-h-screen p-8 bg-slate-50">
      <div className="max-w-3xl mx-auto bg-white p-6 rounded shadow">
        <h1 className="text-2xl font-bold mb-4">Trading Bot — Prototype</h1>
        <div className="flex items-center gap-4 mb-4">
          <div className="text-lg">Price: <span className="font-mono">{price ?? '—'}</span></div>
          <div>
            <button onClick={start} disabled={running} className="px-3 py-1 bg-green-500 text-white rounded mr-2">Start</button>
            <button onClick={stop} disabled={!running} className="px-3 py-1 bg-red-500 text-white rounded">Stop</button>
          </div>
        </div>

        <section className="mb-4">
          <h3 className="font-semibold">Recent trades</h3>
          <ul className="mt-2 space-y-2">
            {trades.map(t => (
              <li key={t.id} className="flex justify-between border p-2 rounded">
                <div>{t.side.toUpperCase()} @ {t.price}</div>
                <div className="text-sm text-slate-500">{new Date(t.time*1000).toLocaleTimeString()}</div>
              </li>
            ))}
            {trades.length===0 && <li className="text-sm text-slate-400">No trades yet.</li>}
          </ul>
        </section>

        <section>
          <h3 className="font-semibold">Notes</h3>
          <p className="text-sm text-slate-600">This is a simulated price feed. Replace backend logic to connect to real broker APIs for live trading after testing.</p>
        </section>
      </div>
    </div>
  );
}
