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

  create(dto: CreateBookDto): Book {
    this.ensureUniqueIsbn(dto.isbn);
    return this.repository.save({
      id: randomUUID(),
      title: dto.title,
      author: dto.author,
      isbn: dto.isbn,
    });
  }

  findAll(): Book[] {
    return this.repository.findAll();
  }

  findOne(id: string): Book {
    const book = this.repository.findById(id);
    if (!book) {
      throw new NotFoundException("Book not found");
    }
    return book;
  }

  update(id: string, dto: UpdateBookDto): Book {
    const book = this.findOne(id);
    if (dto.isbn !== undefined) {
      this.ensureUniqueIsbn(dto.isbn, id);
    }
    return this.repository.save({
      id: book.id,
      title: dto.title ?? book.title,
      author: dto.author ?? book.author,
      isbn: dto.isbn ?? book.isbn,
    });
  }

  private ensureUniqueIsbn(isbn: string, currentId?: string): void {
    const existing = this.repository.findByIsbn(isbn);
    if (existing && existing.id !== currentId) {
      throw new ConflictException("ISBN already exists");
    }
  }
}
