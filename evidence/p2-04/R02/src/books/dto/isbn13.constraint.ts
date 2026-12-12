import {
  ValidatorConstraint,
  ValidatorConstraintInterface,
} from "class-validator";

@ValidatorConstraint({ name: "isbn13", async: false })
export class Isbn13Constraint implements ValidatorConstraintInterface {
  validate(value: unknown): boolean {
    if (typeof value !== "string" || !/^\d{13}$/.test(value)) {
      return false;
    }

    let sum = 0;
    for (let index = 0; index < value.length; index += 1) {
      sum += Number(value[index]) * (index % 2 === 0 ? 1 : 3);
    }
    return sum % 10 === 0;
  }

  defaultMessage(): string {
    return "isbn must be a 13-digit ISBN-13 string with a valid checksum";
  }
}
