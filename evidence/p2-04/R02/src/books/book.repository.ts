import { Book, BookData } from "./book";

export abstract class BookRepository {
  abstract findAll(): Book[];
  abstract findById(id: string): Book | undefined;
  abstract findByIsbn(isbn: string): Book | undefined;
  abstract create(data: BookData): Book;
  abstract update(id: string, data: BookData): Book | undefined;
}
