import { Body, Controller, Get, Param, Patch, Post } from "@nestjs/common";
import { Book } from "./book";
import { BooksService } from "./books.service";
import { CreateBookDto } from "./dto/create-book.dto";
import { UpdateBookDto } from "./dto/update-book.dto";

@Controller("books")
export class BooksController {
  constructor(private readonly books: BooksService) {}

  @Post()
  create(@Body() input: CreateBookDto): Book {
    return this.books.create(input);
  }

  @Get()
  findAll(): Book[] {
    return this.books.findAll();
  }

  @Get(":id")
  findOne(@Param("id") id: string): Book {
    return this.books.findOne(id);
  }

  @Patch(":id")
  update(@Param("id") id: string, @Body() input: UpdateBookDto): Book {
    return this.books.update(id, input);
  }
}
