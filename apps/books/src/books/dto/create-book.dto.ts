import { Transform } from "class-transformer";
import { IsISBN, IsNotEmpty, IsString, Length, Matches } from "class-validator";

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
  @Length(13, 13)
  @Matches(/^[0-9]{13}$/)
  @IsISBN("13")
  isbn!: string;
}
