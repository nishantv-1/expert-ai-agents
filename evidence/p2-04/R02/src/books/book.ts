export interface Book {
  id: string;
  title: string;
  author: string;
  isbn: string;
}

export type BookData = Omit<Book, "id">;
