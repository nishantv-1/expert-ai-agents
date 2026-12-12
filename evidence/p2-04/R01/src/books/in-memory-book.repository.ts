import { Injectable } from "@nestjs/common";
import { randomUUID } from "node:crypto";
import { Book, BookDetails } from "./book";
import { BookRepository } from "./book.repository";

@Injectable()
export class InMemoryBookRepository extends BookRepository {
  private readonly books = new Map<string, Book>();

  findAll(): Book[] {
    return Array.from(this.books.values(), (book) => ({ ...book }));
  }

  findById(id: string): Book | undefined {
    const book = this.books.get(id);
    return book ? { ...book } : undefined;
  }

  findByIsbn(isbn: string): Book | undefined {
    const book = Array.from(this.books.values()).find(
      (candidate) => candidate.isbn === isbn,
    );
    return book ? { ...book } : undefined;
  }

  create(details: BookDetails): Book {
    const book: Book = { ...details, id: randomUUID() };
    this.books.set(book.id, book);
    return { ...book };
  }

  update(id: string, details: BookDetails): Book | undefined {
    if (!this.books.has(id)) {
      return undefined;
    }
    const book: Book = { ...details, id };
    this.books.set(id, book);
    return { ...book };
  }
}
