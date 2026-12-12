import {
  ConflictException,
  Injectable,
  NotFoundException,
} from "@nestjs/common";
import { randomUUID } from "node:crypto";
import { Book } from "./book";
import { BookRepository } from "./book.repository";
import { CreateBookDto } from "./dto/create-book.dto";
import { UpdateBookDto } from "./dto/update-book.dto";

@Injectable()
export class BooksService {
  constructor(private readonly repository: BookRepository) {}

  create(input: CreateBookDto): Book {
    this.ensureUniqueIsbn(input.isbn);
    return this.repository.save({
      id: randomUUID(),
      title: input.title,
      author: input.author,
      isbn: input.isbn,
    });
  }

  findAll(): Book[] {
    return this.repository.findAll();
  }

  findOne(id: string): Book {
    const book = this.repository.findById(id);
    if (book === undefined) throw new NotFoundException("Book not found");
    return book;
  }

  update(id: string, input: UpdateBookDto): Book {
    const book = this.findOne(id);
    if (input.isbn !== undefined) this.ensureUniqueIsbn(input.isbn, id);
    return this.repository.save({
      id: book.id,
      title: input.title === undefined ? book.title : input.title,
      author: input.author === undefined ? book.author : input.author,
      isbn: input.isbn === undefined ? book.isbn : input.isbn,
    });
  }

  private ensureUniqueIsbn(isbn: string, currentId?: string): void {
    const existing = this.repository.findByIsbn(isbn);
    if (existing !== undefined && existing.id !== currentId) {
      throw new ConflictException("ISBN already exists");
    }
  }
}
