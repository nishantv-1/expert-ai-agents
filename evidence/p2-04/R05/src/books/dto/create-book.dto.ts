import { IsString, Matches } from "class-validator";
import { IsIsbn13, Trim } from "./book-validation";

export class CreateBookDto {
  @Trim()
  @IsString()
  @Matches(/\S/, { message: "title must not be blank" })
  title!: string;

  @Trim()
  @IsString()
  @Matches(/\S/, { message: "author must not be blank" })
  author!: string;

  @IsIsbn13()
  isbn!: string;
}
