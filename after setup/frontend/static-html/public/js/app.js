import { api, API_URL } from "./api.js";

document.getElementById("api-url").textContent = API_URL || "(โดเมนเดียวกับหน้าเว็บ)";
const status = document.getElementById("status");

api("/health")
  .then((d) => (status.textContent = `API ตอบกลับ: ${d.status}`))
  .catch((e) => (status.textContent = `เรียก API ไม่สำเร็จ (${e.message})`));
