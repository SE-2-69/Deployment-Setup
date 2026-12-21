import { Body, Controller, Get, Post } from '@nestjs/common';
import { PrismaService } from '../prisma.service.js';

@Controller('items')
export class ItemsController {
  constructor(private readonly prisma: PrismaService) {}

  @Get()
  findAll() {
    return this.prisma.item.findMany({ orderBy: { id: 'asc' } });
  }

  @Post()
  create(@Body() body: { name: string }) {
    return this.prisma.item.create({ data: { name: body.name } });
  }
}
