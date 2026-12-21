import { Component, OnInit, signal } from '@angular/core';
import { RouterOutlet } from '@angular/router';

const API_URL = 'http://localhost:8080';

@Component({
  selector: 'app-root',
  imports: [RouterOutlet],
  templateUrl: './app.html',
  styleUrl: './app.css',
})
export class App implements OnInit {
  protected readonly title = signal('angular');
  protected readonly apiUrl = API_URL;
  protected readonly status = signal('กำลังเรียก API...');

  async ngOnInit() {
    try {
      const res = await fetch(`${API_URL}/health`);
      const data = (await res.json()) as { status: string };
      this.status.set(`API ตอบกลับ: ${data.status}`);
    } catch (e) {
      this.status.set(`เรียก API ไม่สำเร็จ (${(e as Error).message})`);
    }
  }
}
