import axios from "axios";

const API_URL = "http://127.0.0.1:8000";

export const predictPrice = async (qChange, pChange) => {
  const response = await axios.get(`${API_URL}/predict`, {
    params: {
      q_change: qChange,
      p_change: pChange,
    },
  });

  return response.data;
};
