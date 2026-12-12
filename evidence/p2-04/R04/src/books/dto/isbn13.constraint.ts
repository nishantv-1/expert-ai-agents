import {
  ValidatorConstraint,
  ValidatorConstraintInterface,
} from "class-validator";

@ValidatorConstraint({ name: "isbn13", async: false })
export class Isbn13Constraint implements ValidatorConstraintInterface {
  validate(value: unknown): boolean {
    if (
      typeof value !== "string" ||
      value.length !== 13 ||
      !/^[0-9]{13}$/.test(value)
    ) {
      return false;
    }

    const sum = Array.from(value).reduce(
      (total, digit, index) =>
        total + Number(digit) * (index % 2 === 0 ? 1 : 3),
      0,
    );
    return sum % 10 === 0;
  }

  defaultMessage(): string {
    return "isbn must be a 13-digit ISBN-13 string with a valid checksum";
  }
}
