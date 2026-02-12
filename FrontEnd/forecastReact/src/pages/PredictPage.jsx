// src/pages/PredictPage.jsx
import { useState } from "react";
import axios from "axios";

export default function PredictPage() {
  const [qChange, setQChange] = useState("");
  const [pChange, setPChange] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const API_URL = "http://127.0.0.1:8000"; // رابط FastAPI

  const handlePredict = async (e) => {
    e.preventDefault();
    setError("");
    setResult(null);

    if (!qChange || !pChange) {
      setError("يرجى إدخال جميع القيم");
      return;
    }

    try {
      setLoading(true);
      const response = await axios.get(`${API_URL}/predict`, {
        params: { q_change: qChange, p_change: pChange },
      });

      setResult({
        current_price: response.data.current_price,
        predicted_price: response.data.predicted_price,
        decision: response.data.decision,
        profit_loss: response.data.profit_loss,
      });
    } catch (err) {
      console.error(err);
      setError("حدث خطأ في الاتصال بالسيرفر");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-500 to-green-400 font-sans p-4">
      <div className="bg-white p-8 rounded-3xl shadow-2xl w-full max-w-md text-right">
        <h1 className="text-2xl font-bold mb-6 text-center">📈 نظام التنبؤ بالأسعار</h1>

        <form onSubmit={handlePredict} className="space-y-4">
          <div>
            <label className="block font-semibold mb-1">نسبة تغير الكمية (%)</label>
            <input
              type="number"
              value={qChange}
              onChange={(e) => setQChange(e.target.value)}
              placeholder="مثال: 10"
              className="w-full border rounded-xl p-2 focus:outline-none focus:ring-2 focus:ring-blue-400"
            />
          </div>

          <div>
            <label className="block font-semibold mb-1">نسبة تغير السعر (%)</label>
            <input
              type="number"
              value={pChange}
              onChange={(e) => setPChange(e.target.value)}
              placeholder="مثال: 5"
              className="w-full border rounded-xl p-2 focus:outline-none focus:ring-2 focus:ring-blue-400"
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className={`w-full py-2 rounded-xl text-white font-bold ${
              loading ? "bg-gray-400 cursor-not-allowed" : "bg-blue-600 hover:bg-blue-700"
            }`}
          >
            {loading ? "جاري التنبؤ..." : " تنبؤ"}
          </button>
        </form>

        {error && <div className="text-red-600 mt-4 text-center">{error}</div>}

        {result && (
          <div className="bg-gray-100 p-4 rounded-xl mt-6 space-y-2">
            <h2 className="text-xl font-bold mb-2 text-center">نتيجة التنبؤ</h2>
            <div>السعر الحالي: <span className="font-semibold">{result.current_price}</span></div>
            <div>السعر المتوقع: <span className="font-semibold">{result.predicted_price}</span></div>
            <div>القرار: <span className="font-semibold">{result.decision}</span></div>
            <div>الربح / الخسارة: <span className="font-semibold">{result.profit_loss.toFixed(2)}</span></div>
          </div>
        )}
      </div>
    </div>
  );
}
