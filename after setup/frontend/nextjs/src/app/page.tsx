"use client";

import { useEffect, useState } from "react";
import { api, API_URL } from "@/lib/api";

export default function Home() {
  const [status, setStatus] = useState("กำลังเรียก API...");

  useEffect(() => {
    api<{ status: string }>("/health")
      .then((d) => setStatus(`API ตอบกลับ: ${d.status}`))
      .catch((e: Error) => setStatus(`เรียก API ไม่สำเร็จ (${e.message})`));
  }, []);

  return (
    <main style={{ padding: 24 }}>
      <h1>Next.js 15</h1>
      <p>
        API_URL = <code>{API_URL || "(โดเมนเดียวกับหน้าเว็บ)"}</code>
      </p>
      <p>{status}</p>
    </main>
  );
}
