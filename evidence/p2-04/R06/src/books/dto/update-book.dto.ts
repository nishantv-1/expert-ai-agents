import { Transform } from "class-transformer";
import { IsNotEmpty, IsString, Validate, ValidateIf } from "class-validator";
import { Isbn13Constraint } from "./isbn-13.constraint";
import { trimString } from "./trim-string";

export class UpdateBookDto {
  @ValidateIf((_object: unknown, value: unknown) => value !== undefined)
  @Transform(trimString)
  @IsString()
  @IsNotEmpty()
  title?: string;

  @ValidateIf((_object: unknown, value: unknown) => value !== undefined)
  @Transform(trimString)
  @IsString()
  @IsNotEmpty()
  author?: string;

  @ValidateIf((_object: unknown, value: unknown) => value !== undefined)
  @Validate(Isbn13Constraint)
  isbn?: string;
}
