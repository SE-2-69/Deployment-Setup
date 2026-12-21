import { Injectable, OnModuleDestroy } from '@nestjs/common';
import { PrismaPg } from '@prisma/adapter-pg';
import { PrismaClient } from './generated/prisma/client.js';

@Injectable()
export class PrismaService extends PrismaClient implements OnModuleDestroy {
  constructor() {
    super({ adapter: new PrismaPg({ connectionString: 'postgresql://app:change-me@localhost:5432/app_db' }) });
  }

  async onModuleDestroy() {
    await this.$disconnect();
  }
}
