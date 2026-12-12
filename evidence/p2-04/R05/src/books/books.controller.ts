import { Body, Controller, Get, Param, Patch, Post } from "@nestjs/common";
import { Book } from "./book";
import { BooksService } from "./books.service";
import { CreateBookDto } from "./dto/create-book.dto";
import { UpdateBookDto } from "./dto/update-book.dto";

@Controller("books")
export class BooksController {
  constructor(private readonly booksService: BooksService) {}

  @Post()
  create(@Body() input: CreateBookDto): Book {
    return this.booksService.create(input);
  }

  @Get()
  findAll(): Book[] {
    return this.booksService.findAll();
  }

  @Get(":id")
  findOne(@Param("id") id: string): Book {
    return this.booksService.findOne(id);
  }

  @Patch(":id")
  update(@Param("id") id: string, @Body() input: UpdateBookDto): Book {
    return this.booksService.update(id, input);
  }
}
