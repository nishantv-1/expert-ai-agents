import { Transform } from "class-transformer";
import { IsNotEmpty, IsString, Validate } from "class-validator";
import { Isbn13Constraint } from "./isbn13.constraint";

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
  @Validate(Isbn13Constraint)
  isbn!: string;
}
