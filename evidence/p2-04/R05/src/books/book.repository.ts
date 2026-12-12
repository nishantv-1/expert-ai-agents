import { Book } from "./book";

export abstract class BookRepository {
  abstract findAll(): Book[];
  abstract findById(id: string): Book | undefined;
  abstract findByIsbn(isbn: string): Book | undefined;
  abstract save(book: Book): Book;
}
