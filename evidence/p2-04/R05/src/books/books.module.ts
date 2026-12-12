import { Module } from "@nestjs/common";
import { BookRepository } from "./book.repository";
import { BooksController } from "./books.controller";
import { BooksService } from "./books.service";
import { InMemoryBookRepository } from "./in-memory-book.repository";

@Module({
  controllers: [BooksController],
  providers: [
    BooksService,
    InMemoryBookRepository,
    { provide: BookRepository, useExisting: InMemoryBookRepository },
  ],
  exports: [BooksService, BookRepository],
})
export class BooksModule {}
