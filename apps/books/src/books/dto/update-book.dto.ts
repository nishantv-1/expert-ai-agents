import { Transform } from "class-transformer";
import {
  IsISBN,
  IsNotEmpty,
  IsString,
  Length,
  Matches,
  ValidateIf,
} from "class-validator";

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
  @Length(13, 13)
  @Matches(/^[0-9]{13}$/)
  @IsISBN("13")
  isbn?: string;
}
