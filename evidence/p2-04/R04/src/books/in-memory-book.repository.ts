import { Injectable } from "@nestjs/common";
import { Book } from "./book";
import { BookRepository } from "./book.repository";

@Injectable()
export class InMemoryBookRepository extends BookRepository {
  private readonly books = new Map<string, Book>();

  findAll(): Book[] {
    return Array.from(this.books.values(), (book) => ({ ...book }));
  }

  findById(id: string): Book | undefined {
    const book = this.books.get(id);
    return book === undefined ? undefined : { ...book };
  }

  findByIsbn(isbn: string): Book | undefined {
    const book = Array.from(this.books.values()).find(
      (candidate) => candidate.isbn === isbn,
    );
    return book === undefined ? undefined : { ...book };
  }

  save(book: Book): Book {
    this.books.set(book.id, { ...book });
    return { ...book };
  }
}
