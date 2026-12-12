import { Transform } from "class-transformer";
import { IsISBN, IsString, Matches } from "class-validator";

export class CreateBookDto {
  @Transform(({ value }: { value: unknown }) =>
    typeof value === "string" ? value.trim() : value,
  )
  @IsString()
  @Matches(/\S/, { message: "title must not be blank" })
  title!: string;

  @Transform(({ value }: { value: unknown }) =>
    typeof value === "string" ? value.trim() : value,
  )
  @IsString()
  @Matches(/\S/, { message: "author must not be blank" })
  author!: string;

  @IsString()
  @Matches(/^[0-9]{13}$/, { message: "isbn must contain exactly 13 digits" })
  @IsISBN("13")
  isbn!: string;
}
