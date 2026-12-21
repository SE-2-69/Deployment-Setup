import { Controller, Get } from '@nestjs/common';
import { DataSource } from 'typeorm';

@Controller('health')
export class HealthController {
  constructor(private readonly db: DataSource) {}

  // GET /api/health → ใช้เช็คว่า container ทำงาน
  @Get()
  health() {
    return { status: 'ok' };
  }

  // GET /api/health/db → เช็คว่าต่อฐานข้อมูลได้
  @Get('db')
  async healthDb() {
    await this.db.query('SELECT 1');
    return { status: 'ok', database: 'connected' };
  }
}
