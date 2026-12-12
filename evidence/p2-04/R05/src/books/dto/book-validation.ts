import { Transform } from "class-transformer";
import { ValidateBy } from "class-validator";

export function Trim(): PropertyDecorator {
  return Transform(({ value }: { value: unknown }): unknown =>
    typeof value === "string" ? value.trim() : value,
  );
}

export function IsIsbn13(): PropertyDecorator {
  return ValidateBy({
    name: "isIsbn13",
    validator: {
      validate(value: unknown): boolean {
        if (typeof value !== "string" || !/^[0-9]{13}$/.test(value)) {
          return false;
        }

        const sum = [...value].reduce(
          (total, digit, index) =>
            total + Number(digit) * (index % 2 === 0 ? 1 : 3),
          0,
        );
        return sum % 10 === 0;
      },
      defaultMessage: () =>
        "isbn must be a 13-digit ISBN with a valid checksum",
    },
  });
}
