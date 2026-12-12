import { IsString, Matches, ValidateIf } from "class-validator";
import { IsIsbn13, Trim } from "./book-validation";

export class UpdateBookDto {
  @ValidateIf((_object: unknown, value: unknown) => value !== undefined)
  @Trim()
  @IsString()
  @Matches(/\S/, { message: "title must not be blank" })
  title?: string;

  @ValidateIf((_object: unknown, value: unknown) => value !== undefined)
  @Trim()
  @IsString()
  @Matches(/\S/, { message: "author must not be blank" })
  author?: string;

  @ValidateIf((_object: unknown, value: unknown) => value !== undefined)
  @IsIsbn13()
  isbn?: string;
}
