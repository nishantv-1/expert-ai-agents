import { Book, BookDetails } from "./book";

export abstract class BookRepository {
  abstract findAll(): Book[];
  abstract findById(id: string): Book | undefined;
  abstract findByIsbn(isbn: string): Book | undefined;
  abstract create(details: BookDetails): Book;
  abstract update(id: string, details: BookDetails): Book | undefined;
}
