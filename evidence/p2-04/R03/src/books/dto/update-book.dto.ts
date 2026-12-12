import { Transform } from "class-transformer";
import { IsISBN, IsString, Matches, ValidateIf } from "class-validator";

export class UpdateBookDto {
  @ValidateIf((_object: unknown, value: unknown) => value !== undefined)
  @Transform(({ value }: { value: unknown }) =>
    typeof value === "string" ? value.trim() : value,
  )
  @IsString()
  @Matches(/\S/, { message: "title must not be blank" })
  title?: string;

  @ValidateIf((_object: unknown, value: unknown) => value !== undefined)
  @Transform(({ value }: { value: unknown }) =>
    typeof value === "string" ? value.trim() : value,
  )
  @IsString()
  @Matches(/\S/, { message: "author must not be blank" })
  author?: string;

  @ValidateIf((_object: unknown, value: unknown) => value !== undefined)
  @IsString()
  @Matches(/^[0-9]{13}$/, { message: "isbn must contain exactly 13 digits" })
  @IsISBN("13")
  isbn?: string;
}
