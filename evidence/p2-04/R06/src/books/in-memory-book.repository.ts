import { Injectable } from "@nestjs/common";
import { Book } from "./book";
import { BookRepository } from "./book.repository";

@Injectable()
export class InMemoryBookRepository extends BookRepository {
  private readonly books = new Map<string, Book>();

  findAll(): Book[] {
    return [...this.books.values()].map((book) => ({ ...book }));
  }

  findById(id: string): Book | undefined {
    const book = this.books.get(id);
    return book ? { ...book } : undefined;
  }

  findByIsbn(isbn: string): Book | undefined {
    const book = [...this.books.values()].find((entry) => entry.isbn === isbn);
    return book ? { ...book } : undefined;
  }

  save(book: Book): Book {
    this.books.set(book.id, { ...book });
    return { ...book };
  }
}
