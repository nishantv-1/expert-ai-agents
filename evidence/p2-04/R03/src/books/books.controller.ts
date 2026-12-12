import { Body, Controller, Get, Param, Patch, Post } from "@nestjs/common";
import { Book } from "./book";
import { BooksService } from "./books.service";
import { CreateBookDto } from "./dto/create-book.dto";
import { UpdateBookDto } from "./dto/update-book.dto";

@Controller("books")
export class BooksController {
  constructor(private readonly service: BooksService) {}

  @Post()
  create(@Body() input: CreateBookDto): Book {
    return this.service.create(input);
  }

  @Get()
  findAll(): Book[] {
    return this.service.findAll();
  }

  @Get(":id")
  findById(@Param("id") id: string): Book {
    return this.service.findById(id);
  }

  @Patch(":id")
  update(@Param("id") id: string, @Body() input: UpdateBookDto): Book {
    return this.service.update(id, input);
  }
}
