import { Transform } from "class-transformer";
import { IsNotEmpty, IsString, Validate, ValidateIf } from "class-validator";
import { Isbn13Constraint } from "./isbn13.constraint";

export class UpdateBookDto {
  @ValidateIf((_object: unknown, value: unknown) => value !== undefined)
  @Transform(({ value }: { value: unknown }) =>
    typeof value === "string" ? value.trim() : value,
  )
  @IsString()
  @IsNotEmpty()
  title?: string;

  @ValidateIf((_object: unknown, value: unknown) => value !== undefined)
  @Transform(({ value }: { value: unknown }) =>
    typeof value === "string" ? value.trim() : value,
  )
  @IsString()
  @IsNotEmpty()
  author?: string;

  @ValidateIf((_object: unknown, value: unknown) => value !== undefined)
  @IsString()
  @Validate(Isbn13Constraint)
  isbn?: string;
}
