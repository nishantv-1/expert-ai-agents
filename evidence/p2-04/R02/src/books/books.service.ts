import {
  ConflictException,
  Injectable,
  NotFoundException,
} from "@nestjs/common";
import { Book } from "./book";
import { BookRepository } from "./book.repository";
import { CreateBookDto } from "./dto/create-book.dto";
import { UpdateBookDto } from "./dto/update-book.dto";

@Injectable()
export class BooksService {
  constructor(private readonly repository: BookRepository) {}

  create(dto: CreateBookDto): Book {
    this.ensureUniqueIsbn(dto.isbn);
    return this.repository.create({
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
    const existing = this.findOne(id);
    const isbn = dto.isbn ?? existing.isbn;
    this.ensureUniqueIsbn(isbn, id);
    const updated = this.repository.update(id, {
      title: dto.title ?? existing.title,
      author: dto.author ?? existing.author,
      isbn,
    });
    if (!updated) {
      throw new NotFoundException("Book not found");
    }
    return updated;
  }

  private ensureUniqueIsbn(isbn: string, currentId?: string): void {
    const existing = this.repository.findByIsbn(isbn);
    if (existing && existing.id !== currentId) {
      throw new ConflictException("A book with this ISBN already exists");
    }
  }
}
