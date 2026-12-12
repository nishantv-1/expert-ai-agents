import { Transform } from "class-transformer";
import { IsISBN, IsNotEmpty, IsString, Matches } from "class-validator";

export class CreateBookDto {
  @Transform(({ value }: { value: unknown }) =>
    typeof value === "string" ? value.trim() : value,
  )
  @IsString()
  @IsNotEmpty()
  title!: string;

  @Transform(({ value }: { value: unknown }) =>
    typeof value === "string" ? value.trim() : value,
  )
  @IsString()
  @IsNotEmpty()
  author!: string;

  @IsString()
  @Matches(/^[0-9]{13}$/)
  @IsISBN("13")
  isbn!: string;
}
