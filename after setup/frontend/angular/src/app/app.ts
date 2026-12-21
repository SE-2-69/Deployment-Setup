import { Component, OnInit, signal } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { API_URL } from './core/app-config';

@Component({
  selector: 'app-root',
  imports: [RouterOutlet],
  templateUrl: './app.html',
  styleUrl: './app.css',
})
export class App implements OnInit {
  protected readonly title = signal('angular');
  protected readonly apiUrl = API_URL || '(โดเมนเดียวกับหน้าเว็บ)';
  protected readonly status = signal('กำลังเรียก API...');

  async ngOnInit() {
    try {
      const res = await fetch(`${API_URL}/api/health`);
      const data = (await res.json()) as { status: string };
      this.status.set(`API ตอบกลับ: ${data.status}`);
    } catch (e) {
      this.status.set(`เรียก API ไม่สำเร็จ (${(e as Error).message})`);
    }
  }
}
