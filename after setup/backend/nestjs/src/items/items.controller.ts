import { Body, Controller, Get, Post } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { Item } from './item.entity.js';

@Controller('items')
export class ItemsController {
  constructor(@InjectRepository(Item) private readonly items: Repository<Item>) {}

  @Get()
  findAll() {
    return this.items.find({ order: { id: 'ASC' } });
  }

  @Post()
  create(@Body() body: { name: string }) {
    return this.items.save(this.items.create({ name: body.name }));
  }
}
