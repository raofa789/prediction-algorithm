import { useState } from "react";

function PredictionForm({ onPredict }) {
  const [qChange, setQChange] = useState("");
  const [pChange, setPChange] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    onPredict(qChange, pChange);
  };

  return (
    <form onSubmit={handleSubmit}>
      <div>
        <label>نسبة تغير الكمية:</label>
        <input
          type="number"
          value={qChange}
          onChange={(e) => setQChange(e.target.value)}
        />
      </div>

      <div>
        <label>نسبة تغير السعر:</label>
        <input
          type="number"
          value={pChange}
          onChange={(e) => setPChange(e.target.value)}
        />
      </div>

      <button type="submit">تنبؤ</button>
    </form>
  );
}

export default PredictionForm;
