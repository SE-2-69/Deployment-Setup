import { Module } from '@nestjs/common';
import { createObserveModule } from '@nestjs/observe';
import { TypeOrmModule } from '@nestjs/typeorm';
import { AppController } from './app.controller.js';
import { AppService } from './app.service.js';
import { HealthController } from './health.controller.js';
import { Item } from './items/item.entity.js';
import { ItemsController } from './items/items.controller.js';

export const { ObserveModule, ObserveInstrument } = createObserveModule();

@Module({
  imports: [
    // Distributed tracing, auto-correlated logs, request/job metrics, error
    // telemetry, alarms, and more — out of the box. Sign up at https://observe.nestjs.com,
    // then run `npx @nestjs/observe link` to write your key pair into .env.
    ObserveModule.forRoot({
      appKey: process.env.OBSERVE_APP_KEY ?? 'YOUR_APP_KEY',
      appSecret: process.env.OBSERVE_APP_SECRET ?? 'YOUR_APP_SECRET',
      serviceId: 'nestjs',
    }),
    // [DEPLOY] STEP B2: เชื่อมฐานข้อมูลจาก env DATABASE_URL ห้ามเขียน host/password ตายตัว
    //   ในเครื่อง:  postgresql://postgres:postgres@localhost:5432/app_db
    //   ใน Docker: postgresql://app:<password>@postgres:5432/app_db  (postgres = ชื่อ service)
    TypeOrmModule.forRoot({
      type: 'postgres',
      url: process.env.DATABASE_URL,
      entities: [Item],
      // [DEPLOY] STEP B5: สร้างตารางให้อัตโนมัติตอนเริ่ม (ฐานข้อมูลบน server เริ่มจากว่าง)
      // โปรเจกต์ใหญ่ควรใช้ migrations แทน แล้วตั้ง DB_SYNC=false
      synchronize: process.env.DB_SYNC !== 'false',
    }),
    TypeOrmModule.forFeature([Item]),
  ],
  controllers: [AppController, HealthController, ItemsController],
  providers: [AppService],
})
export class AppModule {}
