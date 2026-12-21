import { NestFactory } from '@nestjs/core';
import { AppModule, ObserveInstrument } from './app.module.js';

async function bootstrap() {
  const app = await NestFactory.create(AppModule, {
    instrument: ObserveInstrument,
  });

  // [DEPLOY] STEP B4: ทุก route ขึ้นต้นด้วย /api (reverse proxy ส่ง /api/* มาที่ backend)
  app.setGlobalPrefix('api');

  // [DEPLOY] STEP B3: CORS อ่านจาก env (ไม่ตั้ง = อนุญาตทุก origin ตอน dev)
  app.enableCors({ origin: process.env.CORS_ORIGIN ?? true });

  // [DEPLOY] STEP B1: อ่าน port จาก env (โปรเจกต์ที่สร้างด้วย nest new มีให้แล้ว)
  // และระบุ '0.0.0.0' ให้ชัดว่ารับการเชื่อมต่อจากนอก container
  await app.listen(process.env.PORT ?? 3000, '0.0.0.0');
}
await bootstrap();
