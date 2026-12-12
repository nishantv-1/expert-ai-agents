import { Transform } from "class-transformer";
import { IsNotEmpty, IsString, Validate } from "class-validator";
import { Isbn13Constraint } from "./isbn-13.constraint";
import { trimString } from "./trim-string";

export class CreateBookDto {
  @Transform(trimString)
  @IsString()
  @IsNotEmpty()
  title!: string;

  @Transform(trimString)
  @IsString()
  @IsNotEmpty()
  author!: string;

  @Validate(Isbn13Constraint)
  isbn!: string;
}
